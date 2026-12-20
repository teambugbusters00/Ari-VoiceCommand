"""CPU training for a read-only toy screen-grounding benchmark. No screenshots from users."""
import argparse
from collections import deque
import hashlib
import json
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from sklearn.linear_model import LogisticRegression

LABELS = ("circle", "triangle", "cross", "diamond")
ALIASES = {"circle": "circle", "गोला": "circle", "triangle": "triangle", "त्रिकोण": "triangle",
           "cross": "cross", "क्रॉस": "cross", "diamond": "diamond", "हीरा": "diamond"}
PALETTE = ((39, 103, 179), (32, 142, 99), (161, 49, 85), (137, 79, 181))
ALT_PALETTE = ((215, 73, 35), (23, 144, 166), (167, 124, 39), (99, 53, 183))


def scene(rng, heldout=False, empty=False, final=False):
    """Disjoint layout families and color palettes, with no downloaded data."""
    width, height = ((520, 270) if heldout else (450, 250))
    base = Image.new("RGB", (width, height), (31, 31, 31))
    draw = ImageDraw.Draw(base)
    for y in (18, height - 22):
        draw.rectangle((8, y, width - 8, y + 10), fill=(47, 47, 47))
    slots = ([(110, 54), (335, 52), (162, 163), (393, 155)] if heldout
             else [(34, 52), (133, 135), (236, 46), (343, 131)])
    if final:
        slots = [(82, 146), (221, 50), (350, 141), (430, 56)]
    colors = list(ALT_PALETTE if heldout else PALETTE)
    rng.shuffle(colors)
    labels = list(LABELS)
    rng.shuffle(labels)
    if empty:
        labels = []
    ground = {}
    for label, (x, y), fill in zip(labels, slots, colors):
        x, y = x + rng.randrange(-10, 11), y + rng.randrange(-9, 10)
        w, h = rng.randrange(52, 80), rng.randrange(44, 62)
        draw.rounded_rectangle((x, y, x + w - 1, y + h - 1), radius=rng.randrange(3, 9), fill=fill)
        glyph = Image.new("L", (40, 40), 0)
        g = ImageDraw.Draw(glyph)
        color = rng.randrange(225, 256)
        if label == "circle":
            g.ellipse((8, 8, 32, 32), outline=color, width=3)
        elif label == "triangle":
            g.line([(20, 7), (7, 32), (33, 32), (20, 7)], fill=color, width=3)
        elif label == "cross":
            g.line([(8, 20), (32, 20)], fill=color, width=4)
            g.line([(20, 8), (20, 32)], fill=color, width=4)
        else:
            g.line([(20, 5), (35, 20), (20, 35), (5, 20), (20, 5)], fill=color, width=3)
        glyph = glyph.rotate(rng.uniform(-6, 6) if not heldout else rng.uniform(-13, 13),
                             resample=Image.Resampling.BILINEAR)
        base.paste((245, 245, 245), (x + w // 2 - 20 + rng.randrange(-3, 4),
                                   y + h // 2 - 20 + rng.randrange(-3, 4)), glyph)
        ground[label] = (x, y, x + w, y + h)
    if heldout and rng.random() < 0.65:
        base = ImageEnhance.Brightness(base.filter(ImageFilter.GaussianBlur(0.55))).enhance(rng.uniform(0.89, 1.05))
    return base, ground


def candidates(image):
    rgb = np.asarray(image.convert("RGB"), dtype=np.int16)
    saturated = (rgb.max(axis=2) - rgb.min(axis=2)) >= 45
    h, w = saturated.shape
    result = []
    for y, x in zip(*np.where(saturated)):
        if not saturated[y, x]:
            continue
        saturated[y, x] = False
        q, xmin, xmax, ymin, ymax, n = deque([(x, y)]), x, x, y, y, 0
        while q:
            cx, cy = q.popleft()
            xmin, xmax, ymin, ymax, n = min(xmin, cx), max(xmax, cx), min(ymin, cy), max(ymax, cy), n + 1
            for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                if 0 <= nx < w and 0 <= ny < h and saturated[ny, nx]:
                    saturated[ny, nx] = False
                    q.append((nx, ny))
        bw, bh = xmax - xmin + 1, ymax - ymin + 1
        if 36 <= bw <= 125 and 30 <= bh <= 100 and n >= 0.45 * bw * bh:
            result.append((int(xmin), int(ymin), int(xmax + 1), int(ymax + 1)))
    return result


def features(image, box):
    crop = image.crop(box).convert("L")
    a = np.asarray(crop)
    yy, xx = np.where(a >= 190)
    if len(xx):
        x0, y0, x1, y1 = int(xx.min()), int(yy.min()), int(xx.max()+1), int(yy.max()+1)
        square = max(x1-x0, y1-y0) + 4
        cx, cy = (x0+x1)//2, (y0+y1)//2
        crop = crop.crop((cx-square//2, cy-square//2, cx-square//2+square, cy-square//2+square))
    gray = np.asarray(crop.resize((24, 24), Image.Resampling.BILINEAR), dtype=np.float32)
    return np.clip((gray - 170) / 55, 0, 1).ravel()


def iou(a, b):
    if a is None or b is None:
        return 0.0
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    common = max(0, x1 - x0) * max(0, y1 - y0)
    return common / ((a[2]-a[0])*(a[3]-a[1]) + (b[2]-b[0])*(b[3]-b[1]) - common)


def train(count):
    rng = Random(116)
    xs, ys = [], []
    for _ in range(count):
        image, targets = scene(rng)
        for target, box in targets.items():
            xs.append(features(image, box))
            ys.append(target)
    fitted = LogisticRegression(C=2, max_iter=350, random_state=0).fit(np.asarray(xs), ys)
    return {"version": 1, "labels": fitted.classes_.tolist(),
            "coefficients": np.round(fitted.coef_, 7).tolist(),
            "bias": np.round(fitted.intercept_, 7).tolist()}


def locate(image, instruction, model):
    """Return a bounding box or abstain. Never take a desktop action."""
    label = ALIASES.get(instruction.casefold().strip())
    if label is None:
        return None
    boxes = candidates(image)
    if not boxes:
        return None
    logits = np.asarray([features(image, box) for box in boxes]) @ np.asarray(model["coefficients"]).T + model["bias"]
    exps = np.exp(logits - logits.max(axis=1, keepdims=True))
    probs = exps / exps.sum(axis=1, keepdims=True)
    index = model["labels"].index(label)
    pick = int(np.argmax(probs[:, index]))
    if probs[pick, index] < 0.7 or int(np.argmax(probs[pick])) != index:
        return None
    return boxes[pick]


def evaluate(model, holdout, seed, final=False):
    rng = Random(seed)
    scores, misses = [], 0
    for n in range(holdout):
        image, targets = scene(rng, heldout=True, final=final)
        label = LABELS[n % len(LABELS)]
        score = iou(locate(image, label, model), targets[label])
        scores.append(score)
    for _ in range(12):
        empty, _ = scene(rng, heldout=True, empty=True, final=final)
        misses += locate(empty, "circle", model) is not None
        image, _ = scene(rng, heldout=True, final=final)
        misses += locate(image, "star", model) is not None
    return {"heldout_screens": holdout, "iou_50_hits": sum(v >= 0.5 for v in scores),
            "mean_iou": round(sum(scores) / len(scores), 4),
            "out_of_scope_checks": 24, "out_of_scope_false_targets": misses}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--train-screens", type=int, default=180)
    ap.add_argument("--test-screens", type=int, default=80)
    args = ap.parse_args()
    model = train(args.train_screens)
    dev = evaluate(model, 80, 81471)
    metrics = evaluate(model, args.test_screens, 90351, final=True)
    metrics["development_iou_50_hits"] = dev["iou_50_hits"]
    metrics["train_screens"] = args.train_screens
    if metrics["iou_50_hits"] < 0.8 * args.test_screens or metrics["out_of_scope_false_targets"]:
        raise SystemExit(f"Evaluation failed: {metrics}")
    args.output.mkdir(parents=True, exist_ok=True)
    artifact = (json.dumps(model, sort_keys=True, separators=(",", ":")) + "\n").encode()
    (args.output / "model.json").write_bytes(artifact)
    metrics["model_sha256"] = hashlib.sha256(artifact).hexdigest()
    (args.output / "metrics.json").write_text(json.dumps(metrics, indent=2, sort_keys=True) + "\n")
    screen, _ = scene(Random(711), heldout=True)
    box = locate(screen, "त्रिकोण", model)
    if box is None:
        raise SystemExit("Example image produced no target")
    ImageDraw.Draw(screen).rectangle(box, outline=(255, 225, 70), width=3)
    screen.save(args.output / "example.png")
    print(json.dumps(metrics, sort_keys=True))


if __name__ == "__main__":
    main()

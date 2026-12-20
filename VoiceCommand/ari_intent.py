"""Train or evaluate Ari's bounded offline command-hint classifier."""
from collections import Counter
from functools import lru_cache
import json
import math
from pathlib import Path
import sys
import unicodedata

ROOT = Path(__file__).resolve().parent
TRAIN = {
    "calculator": ["please open the calculator", "launch calculator", "start the calculator app", "run the calculator app", "can you bring up calculator", "कैलकुलेटर चालू करो", "कैलकुलेटर खोल दो", "calculator chalu karo", "calc kholna", "launch calc"],
    "notepad": ["please open the notepad app", "launch notepad", "start windows notepad", "run the notepad app", "bring up notepad", "नोटपैड चालू करो", "नोटपैड खोल दो", "notepad chalu karo", "open the text editor notepad", "notepad kholna"],
    "chrome": ["please start google chrome", "launch chrome browser", "open the chrome browser", "run chrome", "bring up google chrome", "क्रोम चालू करो", "क्रोम खोल दो", "chrome chalu karo", "chrome kholna", "start the chrome app"],
    "unknown": ["what is the weather", "tell me a joke", "write a note", "what is notepad", "chrome troubleshooting help", "find the answer to two plus two", "don't open anything", "open settings", "delete a file", "send this email", "क्रोम क्या है", "नोटपैड मत खोलो", "गाना सुनाओ", "मौसम कैसा है", "calculator kya hota hai", "restart my pc", "search youtube", "open the camera", "make lunch", "how do i change chrome homepage"]
}

# Separate authored smoke-test utterances; not a real-world benchmark.
HOLDOUT = {
    "calculator": ["could you launch the calculator for me", "open the Windows calculator please", "कैलकुलेटर शुरू करो", "calculator khol do"],
    "notepad": ["bring up my notepad app", "could you start notepad", "नोटपैड शुरू करो", "notepad khol do please"],
    "chrome": ["could you open up the chrome app", "launch the Google Chrome browser", "क्रोम शुरू करो", "chrome browser khol do"],
    "unknown": ["please start Paint", "do not open chrome", "what is a calculator used for", "search the browser for train tickets", "नोटपैड क्या होता है", "calculator मत खोलो", "open notepad and delete all files", "install an update", "व्हाट्सऐप खोलो", "show me youtube"]
}

COMMANDS = {"calculator": "Open Calculator", "notepad": "Open Notepad", "chrome": "Open Chrome"}
APP_NAMES = {
    "calculator": {"calculator", "calc", "कैलकुलेटर"},
    "notepad": {"notepad", "नोटपैड"},
    "chrome": {"chrome", "क्रोम"},
}
STOP_WORDS = set("not never no without and then search delete remove send what how मत नहीं क्यों क्या और फिर मिटाओ भेजो सर्च".split())


def words(text):
    normalized = "".join(c if unicodedata.category(c)[0] in {"L", "M", "N"} else " "
                         for c in unicodedata.normalize("NFKC", text).casefold())
    return normalized.split()


def features(text):
    tokens = words(text)
    padded = "^" + " ".join(tokens) + "$"
    return set("w:" + w for w in tokens) | {
        "g:" + padded[i:i+n] for n in (3, 4) for i in range(len(padded) - n + 1)
    }


def train(samples):
    output = {}
    for label, rows in samples.items():
        counts = Counter(f for row in rows for f in features(row))
        norm = math.sqrt(sum(value**2 for value in counts.values()))
        output[label] = {k: round(v / norm, 8) for k, v in sorted(counts.items())}
    return {"version": 1, "centroids": output}


def recognize(text, model):
    if not 1 <= len(text) <= 180:
        return "unknown"
    tokens = set(words(text))
    viable = {k for k, aliases in APP_NAMES.items() if tokens & aliases}
    if len(viable) != 1 or tokens & STOP_WORDS or any(x in text for x in ("://", ";", "\n", "--")):
        return "unknown"
    fs = features(text)
    if not fs:
        return "unknown"
    scores = sorted(((sum(proto.get(f, 0) for f in sorted(fs)) / math.sqrt(len(fs)), label)
                     for label, proto in model["centroids"].items()), reverse=True)
    (score, label), (second, _) = scores[:2]
    return label if label in viable and score >= 0.15 and score - second >= 0.035 else "unknown"


def suggest(text, model):
    return COMMANDS.get(recognize(text, model))


@lru_cache(maxsize=1)
def load_model():
    with (ROOT / "ari_intent_model.json").open(encoding="utf-8") as file:
        model = json.load(file)
    if model.get("version") != 1 or set(model.get("centroids", {})) != set(TRAIN):
        raise ValueError("Unknown offline hint model format")
    return model


def offline_hint(text):
    try:
        return suggest(text, load_model())
    except (OSError, ValueError, AttributeError, KeyError, TypeError):
        return None


def evaluate(model):
    pairs = [(expected, recognize(text, model)) for expected, rows in HOLDOUT.items() for text in rows]
    return {"train_examples": sum(map(len, TRAIN.values())), "heldout_examples": len(pairs),
            "correct": sum(a == b for a, b in pairs),
            "supported_recognized": sum(a == b and a != "unknown" for a, b in pairs),
            "unsupported_abstained": sum(a == b == "unknown" for a, b in pairs),
            "wrong_app": sum(a != b and b != "unknown" for a, b in pairs)}


def main():
    mode = sys.argv[1] if len(sys.argv) == 2 else "--check"
    if mode == "--validate":
        model = load_model()
        print(json.dumps(evaluate(model), sort_keys=True))
        return
    model = train(TRAIN)
    serialized = json.dumps(model, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
    path = ROOT / "ari_intent_model.json"
    if mode == "--train":
        path.write_text(serialized, encoding="utf-8")
    elif mode == "--check":
        if path.read_text(encoding="utf-8") != serialized:
            raise SystemExit("Model artifact does not reproduce.")
    else:
        raise SystemExit("use --train, --check or --validate")
    metrics = evaluate(model)
    print(json.dumps(metrics, sort_keys=True))
    if metrics["wrong_app"] or metrics["supported_recognized"] < 9:
        raise SystemExit("Offline command-hint evaluation did not pass.")


if __name__ == "__main__":
    main()

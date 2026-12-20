# Ari Marketplace

This directory contains the marketplace implementation for Ari plugins.

- `supabase/`: database migrations, storage policies, and Edge Functions.
- `.github/workflows/`: marketplace verification workflows.
- `marketplace/scripts/`: scripts used for GitHub Actions checks.
- `web/`: Next.js frontend.
- `ari_integration/`: integration modules and examples for the desktop app.

For development, use `web/.env.local.example` as a template for local configuration, then use the project's normal dependency and development commands. Environment variables for Supabase Edge Functions must be configured separately at deployment. Never commit real credentials.

GitHub only discovers workflows placed at the repository root's `.github/workflows/`. Plugin ZIP files declare an entry point in `plugin.json`; the entry filename is not required to be `main.py`. Review plugin code and provenance before installing anything. The restricted Windows preview does not load marketplace plugins.

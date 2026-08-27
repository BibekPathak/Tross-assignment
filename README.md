# LinkedIn Profile API

Hosted HTTP API that accepts a LinkedIn profile URL and returns profile
information as structured JSON.

> Work in progress — Phase 1 (POC) scaffolding. Full README (setup, API docs,
> approach, known limitations) lands in a later phase.

## Status

- [x] Repo scaffold
- [ ] URL validation
- [ ] Pydantic models
- [ ] Extractor protocol
- [ ] `generate_auth_state.py`
- [ ] `inspect_profile.py`
- [ ] POC extraction (hard gate)
- [ ] Production hardening
- [ ] Deploy to Render
- [ ] README + reverse-engineering notes

## Secrets policy

Session credentials are provided as a base64-encoded Playwright storage state
via the `LINKEDIN_AUTH_STATE` environment variable. Never commit `.env`,
`auth_state.json`, `cookies.json`, `session.json`, or any storage state files.
See `.env.example`.

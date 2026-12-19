# Deployment and production-readiness notes

## Current status

The project runs locally as a portfolio/demo web application and is also deployed at https://ai-based-autonomous-navigation-system-jt5v.onrender.com as a one-instance Render Free web service in Oregon. The Render service follows the repository's `main` branch, builds with `pip install -r requirements.txt`, and starts with `python src/server.py`. The server binds to `0.0.0.0` by default and honors Render's `PORT` first, with `NAV_PORT` as the local fallback.

The public Render instance is for portfolio demonstration only, not a production SaaS or safety-critical navigation service. It has no managed database or persistent disk configured; SQLite data under `data/navigation.db` is stored on the instance filesystem and may be lost on redeploy, restart or suspension. Use synthetic demo credentials only. No custom domain, Google OAuth provider, or email verification provider is configured.

## Local environment variables

Copy `.env.example` to `.env` only if useful for your own notes; the server does not automatically load dotenv files. Set process environment values before launching:

- `NAV_HOST` — default `0.0.0.0`.
- `NAV_PORT` — default `8000`.
- `NAV_DB_PATH` — optional SQLite file path, default `data/navigation.db`.

Provider variable names in `.env.example` are examples for future work only; no OAuth/email callback exists in this application.

## Recommended production architecture (future work)

1. Move the API into a supported production framework/server (e.g. FastAPI behind Uvicorn or Flask behind a production WSGI server), pin supported versions, add structured logs and graceful shutdown.
2. Serve static frontend assets through the production web server/CDN with an explicit same-origin API route or configured trusted proxy; ensure CORS is restrictive if origins differ.
3. Replace local demo identity with an audited provider or implement the full lifecycle: verified identities, secure reset, CSRF protection, rate limiting, session revocation, brute-force protection and account data policies. Use HTTPS secure cookies and strong key rotation.
4. Use a managed database with migrations, backups, least-privilege credentials and data-retention policy. Current SQLite/file storage is local and not distributed.
5. Configure TLS/HTTPS at a reverse proxy or managed platform; set an explicit trusted-host allowlist, request-size limits and security headers/CSP. Add health checks, monitoring and backups.
6. Validate request schemas, reject untrusted images by type/size, add upload quotas and isolate image processing in a resource-limited worker for public use.
7. Add automated CI for tests, dependency/security review, browser smoke tests, and release artifacts.

## Generic deployment sequence

- Build a release bundle without local SQLite files, `.env`, credentials, caches, or `.venv`.
- Create the selected backend service and configure its runtime environment; deploy a static frontend or serve it through the API service.
- Set the production database path/connection string and initialize/migrate the schema through a controlled deployment step.
- Restrict inbound traffic, enforce HTTPS and verify `/api/health`, login/session paths, navigation requests and upload limits.
- Configure a custom DNS domain only after purchasing/authorizing a domain and receiving a verified deployment hostname. Add the required DNS records at the registrar and issue/validate HTTPS. This project has no registered domain and no claim about domain availability.
- Update Google OAuth authorized origins and redirect URI only after an OAuth callback has actually been implemented and the production domain is verified. A client ID/secret alone does not make OAuth functional.
- Configure a transactional email provider and prove delivery plus verification-token lifecycle before claiming email verification support.

## OAuth and email setup caveat

The login/signup UI deliberately discloses that Google OAuth and email delivery are not configured. To add them, implement server-side provider flows, callback/redirect validation, state/nonce handling, token exchange, secure account linking and test credentials in a secret manager; then register exact development/production origins with the provider. Email verification additionally needs signed, expiring, single-use tokens and a real SMTP/API integration. Do not commit secrets or present a future configuration variable as a working integration.

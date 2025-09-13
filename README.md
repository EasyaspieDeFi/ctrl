# ctrl

Controller trading prototype for Hyperliquid/Lighter with gamepad support.

## Layout
- `server/` — FastAPI app (systemd service `controller-trader-ctrl.service`).
- `web/` — static site (paperpad.html, testpad.html, bootstrap JS, etc).
- `infra/nginx/ctrl.onpointalgos.com.conf` — Nginx vhost (Basic Auth + /api proxy).
- `infra/systemd/controller-trader-ctrl.service` — systemd unit.

## Secrets
- Create `server/.env` from `.env.example` on the server. **Never commit** real keys.
- CSRF header is injected at deploy time; in `web/paperpad.html` it is `__INJECT_AT_DEPLOY__`.

## Quick restore (high level)
1. Install Python/venv; `pip install -r server/requirements.txt`
2. Put real `server/.env` with CTRL_CSRF_KEY, HL_*, etc.
3. `systemctl enable --now controller-trader-ctrl`
4. Install nginx vhost & reload nginx
5. Replace `__INJECT_AT_DEPLOY__` in the HTML with your real CSRF key on the server.

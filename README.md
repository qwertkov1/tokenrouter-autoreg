# tokenrouter-autoreg

Mass account registration + free API key farm for [TokenRouter](https://www.tokenrouter.com/) — an LLM API gateway (new-api fork) with genuinely free models.

> **🤖 Give this to your AI agent:** [`AGENT.md`](AGENT.md) — copy-paste instructions that let any coding agent set up and run the whole farm autonomously.

## What you get

- **`deepseek/deepseek-v4.1-flash-1017-free`** — real DeepSeek V4.1-flash with reasoning, verified 200 OK, no rate limit observed (100 sequential + 20 parallel requests all passed)
- **`z-ai/glm-5.3-flash-free`** — also works free
- Paid models require balance (`insufficient_user_quota` on $0 accounts)

## Pipeline

1. **Signup** — email + password + 6-digit code (Gmail dot-variants all land in one inbox) + invisible Turnstile → GraphQL `emailRegister` on `api-backend.palebluedot.ai`
2. **Login** — Verification Code tab (password tab has no Turnstile widget)
3. **API key** — `POST /backend-api/api/token/` via page-context fetch → response `data.key` is the ONLY place the full key appears
4. **Farm loop** — cron-driven, one account per tick, state in `bank/done.txt` + `bank/keys.txt`

## Key files

| File | Purpose |
|---|---|
| `scripts/tr_farm_loop.py` | Core farm: signup → verify → login → create key → save. `variants()` generates Gmail dot-aliases |
| `scripts/tr_farm_cron.py` | Cron wrapper — one attempt per run, prints FARM OK/FAIL |
| `scripts/tr_verify_login.py` | Login via verification-code tab (works when password login is broken) |
| `scripts/tr_mkkey.py` | Create API key via authed page fetch, prints full key |
| `scripts/tr_api_page.py` | Generic authed GET template (JWT + TokenRouter-User headers) |
| `scripts/tr_getjwt.py` | Dump JWT/uid from localStorage to files |

## Auth internals (reversed)

- Console SPA → `pbd-login` bridge exchanges localStorage JWT for `cliToken` + session cookie
- Backend: `https://tokenrouter-backend-api.tokenrouter.com/backend-api` (new-api fork)
- **Direct curl/python to backend-api 401s** — CORS + session binding. All API calls must go through `page.evaluate(fetch)` inside the logged-in tab on `www.tokenrouter.com`
- Headers: `Authorization: Bearer <pbd_main_token JWT>` + `TokenRouter-User: <tokenRouterUserId>` + `credentials:'include'`
- Register mutation: GraphQL `emailRegister` on `https://api-backend.palebluedot.ai/graphql` (introspection disabled)
- Rate limit: "Too many verification attempts" is **per-IP**, not per-email — rotate egress or pace attempts (~45min)

## Usage

```bash
pip install playwright
python scripts/tr_farm_loop.py [start_idx] [count]   # manual batch
# cron: copy tr_farm_cron.py to $HERMES_HOME/scripts/, schedule every 45m, no_agent
```

Chrome must be running with `--remote-debugging-port=9333` (any real Chrome profile — Turnstile trust matters; fresh profiles on datacenter IPs get hard challenges).

Gmail IMAP creds are read from `tmp/obvious/gmail_mail.py` (not included — supply your own reader).

## Files NOT included

`bank/` (keys, passwords, done-state), JS chunks, screenshots — kept local.

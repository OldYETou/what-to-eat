# What to Eat / 吃什么

Render settings:
- Language: Python 3
- Build: pip install -r requirements.txt
- Start: uvicorn webapp.app:app --host 0.0.0.0 --port $PORT --workers 1
- Health check: /api/health
- Secret environment variable: QWEN_API_KEY
- Paid persistent disk mount: /var/data
- Environment variable: EAT_DB_PATH=/var/data/local.sqlite3

Use one instance and one worker. Render's RENDER_EXTERNAL_HOSTNAME is allowed automatically; custom domains require adding that hostname to the server allowlist. Same-origin and CSRF checks remain enabled. Session cookies are Secure on Render.

No credentials or user database are included. Without a persistent disk, local accounts and history are lost on restart. English result translation uses an additional model call.

https://render.com/docs/deploy-fastapi
https://render.com/docs/disks

# ByteCafe — Cookie Monster CTF

Medium web exploitation challenge.

## Run

### Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 app.py
```

Open http://127.0.0.1:5000

Credentials: `employee` / `coffee123`

## Intended exploit

The `session` cookie contains Base64-encoded JSON:

`{"user":"employee","role":"employee"}`

The server incorrectly trusts the client-controlled `role`. Decode the cookie, change the role to `admin`, re-encode it, replace the cookie in browser DevTools, refresh, then open the Secret Vault.

This application is intentionally vulnerable. Run it only in an isolated CTF environment.

# ByteCafe — Cookie Monster CTF

XSS based web exploitation.

## Run

### Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 app.py
```

Open http://127.0.0.1:5000

Create a customer or employee account from the corresponding portal to sign in.

## Intended exploit

The `session` cookie contains Base64-encoded JSON:

`{"user":"your-username","role":"employee"}`

The server incorrectly trusts the client-controlled `role`. Decode the cookie, change the role to `admin`, re-encode it, replace the cookie in browser DevTools, refresh, then open the Secret Vault.

This application is intentionally vulnerable. Run it only in an isolated CTF environment.

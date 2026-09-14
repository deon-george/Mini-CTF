
from flask import Flask, request, redirect, make_response, render_template
import base64, json

app = Flask(__name__)
FLAG = "FLAG{deon-george}"

def encode_session(user="employee", role="employee"):
    raw = json.dumps({"user": user, "role": role}, separators=(",", ":"))
    return base64.b64encode(raw.encode()).decode()

def decode_session(value):
    try:
        return json.loads(base64.b64decode(value).decode())
    except Exception:
        return None

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form.get("username") == "employee" and request.form.get("password") == "coffee123":
            response = make_response(redirect("/dashboard"))
            # INTENTIONAL CTF VULNERABILITY:
            # The server trusts the client-controlled role inside the cookie.
            response.set_cookie("session", encode_session())
            return response
        return render_template("login.html", error="Invalid credentials.")
    return render_template("login.html", error=None)

def current_session():
    return decode_session(request.cookies.get("session", ""))

@app.route("/dashboard")
def dashboard():
    session = current_session()
    if not session:
        return redirect("/login")
    return render_template("dashboard.html", user=session.get("user"), role=session.get("role"))

@app.route("/profile")
def profile():
    session = current_session()
    if not session:
        return redirect("/login")
    return render_template("profile.html", user=session.get("user"), role=session.get("role"))

@app.route("/orders")
def orders():
    session = current_session()
    if not session:
        return redirect("/login")
    return render_template("orders.html", user=session.get("user"))

@app.route("/reports", methods=["GET", "POST"])
def reports():
    session = current_session()
    if not session:
        return redirect("/login")
    submitted = request.method == "POST"
    return render_template("reports.html", user=session.get("user"), submitted=submitted)

@app.route("/admin")
def admin():
    session = current_session()
    if not session:
        return redirect("/login")
    if session.get("role") != "admin":
        return render_template("forbidden.html"), 403
    return render_template("admin.html", user=session.get("user"))

@app.route("/vault")
def vault():
    session = current_session()
    if not session:
        return redirect("/login")
    if session.get("role") != "admin":
        return render_template("forbidden.html"), 403
    return render_template("vault.html", flag=FLAG)

@app.route("/logout")
def logout():
    response = make_response(redirect("/"))
    response.delete_cookie("session")
    return response

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)

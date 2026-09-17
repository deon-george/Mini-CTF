from flask import Flask, request, redirect, make_response, render_template
import base64, json

app = Flask(__name__)
FLAG = "FLAG{Luxar-Converge}"

# Employee directory for reconnaissance phase
EMPLOYEES = {
    "100": {"name": "AMAL", "role": "CTO", "coffee": "Decaf (none)"},
    "101": {"name": "Alice", "role": "Barista", "coffee": "Oat Latte"},
    "102": {"name": "Bob", "role": "Barista", "coffee": "Espresso"},
    "103": {"name": "Carol", "role": "Manager", "coffee": "Cappuccino"},
    "104": {"name": "David", "role": "Manager", "coffee": "Decaf (none)"},
    "105": {"name": "Deon", "role": "Tech Lead", "coffee": "Decaf (none)"},
    "106": {"name": "Karthik", "role": "CTO", "coffee": "Decaf (none)"},
    "107": {"name": "Diya", "role": "CTO", "coffee": "Decaf (none)"},
    "108": {"name": "JOHAN", "role": "Tech Lead", "coffee": "Decaf (none)"},
    "109": {"name": "SIVAPRIYA", "role": "VOLUNTEER", "coffee": "Decaf (none)"},

}

def encode_session(user="employee", role="employee"):
    raw = json.dumps({"user": user, "role": role}, separators=(",", ":"))
    return base64.b64encode(raw.encode()).decode()

def decode_session(value):
    try:
        return json.loads(base64.b64decode(value).decode())
    except Exception:
        return None

def current_session():
    return decode_session(request.cookies.get("session", ""))

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/robots.txt")
def robots():
    response = make_response("User-agent: *\nDisallow: /admin\n")
    response.headers["Content-Type"] = "text/plain"
    return response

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

@app.route("/dashboard")
def dashboard():
    session = current_session()
    if not session:
        return redirect("/login")
    return render_template("dashboard.html", user=session.get("user"), role=session.get("role"))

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

@app.route("/vault", methods=["GET", "POST"])
def vault():
    session = current_session()
    if not session:
        return redirect("/login")
    if session.get("role") != "admin":
        return render_template("forbidden.html"), 403
    error = None
    unlocked = False
    if request.method == "POST":
        code = request.form.get("recovery_code", "").strip()
        if code == "7392":
            unlocked = True
        else:
            error = "Invalid recovery code."
    return render_template("vault.html", flag=FLAG, unlocked=unlocked, error=error)

@app.route("/profile")
def profile():
    session = current_session()
    if not session:
        return redirect("/login")
    emp_id = request.args.get("id", "")
    if emp_id:
        emp = EMPLOYEES.get(emp_id)
        if emp is None:
            return render_template("profile.html", user=session.get("user"), role=session.get("role"), not_found=True, emp_id=emp_id)
        show_recovery = (emp_id == "104")
        recovery_code = "7392" if show_recovery else None
        return render_template("profile.html", user=session.get("user"), role=session.get("role"), employee=emp, recovery_code=recovery_code)
    return render_template("profile.html", user=session.get("user"), role=session.get("role"))

@app.route("/logout")
def logout():
    response = make_response(redirect("/"))
    response.delete_cookie("session")
    return response

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)

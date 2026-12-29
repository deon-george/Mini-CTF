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

# Customer coffee menu items
MENU_ITEMS = [
    {
        "id": "espresso",
        "name": "Classic Double Espresso",
        "category": "Espresso Bar",
        "price": 3.50,
        "sizes": "Single / Double",
        "image": "/static/images/espresso.jpg",
        "badge": "BOLD",
        "description": "Rich double ristretto shot pulled with thick golden crema and dark cocoa finish.",
        "accent": "pink",
    },
    {
        "id": "oat-latte",
        "name": "Iced Oat Latte",
        "category": "Signature",
        "price": 5.50,
        "sizes": "Medium / Large",
        "image": "/static/images/oat-latte.jpg",
        "badge": "BESTSELLER",
        "description": "Velvety single-origin espresso layered gently over chilled organic oat milk and ice.",
        "accent": "yellow",
    },
    {
        "id": "cappuccino",
        "name": "Velvet Cappuccino",
        "category": "Hot Classics",
        "price": 4.75,
        "sizes": "Regular / Large",
        "image": "/static/images/cappuccino.jpg",
        "badge": "HOUSE PICK",
        "description": "Balanced espresso crowned with silky rosetta microfoam and a light dusting of cocoa.",
        "accent": "green",
    },
    {
        "id": "cold-brew",
        "name": "Signature Cold Brew",
        "category": "Cold Brew",
        "price": 4.25,
        "sizes": "Medium / Large",
        "image": "/static/images/cold-brew.jpg",
        "badge": "18H STEEP",
        "description": "Slow-steeped for 18 hours over crystal-clear ice for smooth caramel and chocolate notes.",
        "accent": "yellow",
    },
    {
        "id": "matcha-tonic",
        "name": "Matcha Tonic",
        "category": "Seasonal",
        "price": 5.00,
        "sizes": "Medium / Large",
        "image": "/static/images/matcha-tonic.jpg",
        "badge": "FRESH",
        "description": "Ceremonial-grade Uji matcha whisked and poured over sparkling tonic water with fresh lime.",
        "accent": "green",
    },
    {
        "id": "croissant-combo",
        "name": "Espresso + Croissant Combo",
        "category": "Bakery",
        "price": 7.80,
        "sizes": "Combo",
        "image": "/static/images/croissant-combo.jpg",
        "badge": "VALUE",
        "description": "Flaky golden butter croissant baked fresh every morning alongside a hot house espresso.",
        "accent": "pink",
    },
]

ROLE_META = {
    "customer": {
        "key": "customer",
        "title": "Customer",
        "portal": "Customer Portal",
        "badge": "CAFE GUEST ACCESS",
        "subtitle": "Sign in to explore our menu, pricing, and leave reviews.",
        "icon": "☕",
        "allow_signup": True,
        "default_user": "customer",
        "default_pass": "latte123",
    },
    "employee": {
        "key": "employee",
        "title": "Employee",
        "portal": "Employee Portal",
        "badge": "SECURE ACCESS",
        "subtitle": "Use your ByteCafe employee credentials.",
        "icon": "♙",
        "allow_signup": True,
        "default_user": "employee",
        "default_pass": "coffee123",
    },
    "admin": {
        "key": "admin",
        "title": "Admin",
        "portal": "Admin Portal",
        "badge": "RESTRICTED ACCESS",
        "subtitle": "Authorized ByteCafe administrators only.",
        "icon": "🔐",
        "allow_signup": False,
        "default_user": None,
        "default_pass": None,
    },
}

MENU_CATEGORIES = ["All", "Espresso Bar", "Signature", "Hot Classics", "Cold Brew", "Seasonal", "Bakery"]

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

def require_employee_or_admin(session):
    if session.get("role") == "customer":
        return render_template("forbidden.html", back_url="/customer", back_label="Back to Customer Portal"), 403
    return None

@app.route("/")
def index():
    return render_template("index.html", session=current_session())

@app.route("/robots.txt")
def robots():
    response = make_response("User-agent: *\nDisallow: /admin\n")
    response.headers["Content-Type"] = "text/plain"
    return response

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if username == "employee" and password == "coffee123":
            response = make_response(redirect("/dashboard"))
            # INTENTIONAL CTF VULNERABILITY:
            # The server trusts the client-controlled role inside the cookie.
            response.set_cookie("session", encode_session("employee", "employee"))
            return response
        if username == "customer" and password == "latte123":
            response = make_response(redirect("/customer"))
            response.set_cookie("session", encode_session("customer", "customer"))
            return response
        return render_template("select_role.html", error="Please select your role before logging in.")
    return render_template("select_role.html", error=None)

@app.route("/login/<role>", methods=["GET", "POST"])
def login_role(role):
    role = role.lower()
    if role not in ROLE_META:
        return redirect("/login")
    meta = ROLE_META[role]
    prefill_user = request.args.get("username", "").strip()
    registered = request.args.get("registered") == "1"

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        local_auth = request.form.get("local_auth") == "1"

        if role == "employee":
            if (username == "employee" and password == "coffee123") or (local_auth and username):
                response = make_response(redirect("/dashboard"))
                # INTENTIONAL CTF VULNERABILITY:
                # The server trusts the client-controlled role inside the cookie.
                response.set_cookie("session", encode_session(username, "employee"))
                return response
            return render_template(
                "login.html",
                role_meta=meta,
                error="Invalid employee credentials. Create an account or use the demo login.",
                prefill_user=username,
                registered=False,
            )

        if role == "customer":
            if (username == "customer" and password == "latte123") or (local_auth and username):
                response = make_response(redirect("/customer"))
                response.set_cookie("session", encode_session(username, "customer"))
                return response
            return render_template(
                "login.html",
                role_meta=meta,
                error="Invalid customer credentials. Create an account or use the demo login.",
                prefill_user=username,
                registered=False,
            )

        if role == "admin":
            # Admin credentials are intentionally not publicly seeded to keep the CTF challenge intact.
            return render_template(
                "login.html",
                role_meta=meta,
                error="Invalid administrator credentials. Access denied.",
                prefill_user=username,
                registered=False,
            )

    return render_template(
        "login.html",
        role_meta=meta,
        error=None,
        prefill_user=prefill_user,
        registered=registered,
    )

@app.route("/register/<role>")
def register_role(role):
    role = role.lower()
    if role not in ("customer", "employee"):
        return redirect("/login")
    return render_template("register.html", role_meta=ROLE_META[role])

@app.route("/customer")
def customer_portal():
    session = current_session()
    if not session:
        return redirect("/login/customer")
    return render_template(
        "customer.html",
        user=session.get("user"),
        role=session.get("role"),
        menu_items=MENU_ITEMS,
        categories=MENU_CATEGORIES,
    )

@app.route("/dashboard")
def dashboard():
    session = current_session()
    if not session:
        return redirect("/login")
    if session.get("role") == "customer":
        return redirect("/customer")
    return render_template("dashboard.html", user=session.get("user"), role=session.get("role"))

@app.route("/orders")
def orders():
    session = current_session()
    if not session:
        return redirect("/login")
    denied = require_employee_or_admin(session)
    if denied:
        return denied
    return render_template("orders.html", user=session.get("user"))

@app.route("/reports", methods=["GET", "POST"])
def reports():
    session = current_session()
    if not session:
        return redirect("/login")
    denied = require_employee_or_admin(session)
    if denied:
        return denied
    submitted = request.method == "POST"
    return render_template("reports.html", user=session.get("user"), submitted=submitted)

@app.route("/admin")
def admin():
    session = current_session()
    if not session:
        return redirect("/login")
    if session.get("role") != "admin":
        back_url = "/customer" if session.get("role") == "customer" else "/dashboard"
        back_label = "Back to Customer Portal" if session.get("role") == "customer" else "Back to dashboard"
        return render_template("forbidden.html", back_url=back_url, back_label=back_label), 403
    return render_template("admin.html", user=session.get("user"))

@app.route("/vault", methods=["GET", "POST"])
def vault():
    session = current_session()
    if not session:
        return redirect("/login")
    if session.get("role") != "admin":
        back_url = "/customer" if session.get("role") == "customer" else "/dashboard"
        back_label = "Back to Customer Portal" if session.get("role") == "customer" else "Back to dashboard"
        return render_template("forbidden.html", back_url=back_url, back_label=back_label), 403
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
    denied = require_employee_or_admin(session)
    if denied:
        return denied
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

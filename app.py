
import json
import os
import sqlite3
from datetime import datetime
from flask import Flask, jsonify, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "watch-store-demo-secret-key")
DB_PATH = os.environ.get("DB_PATH", "/data/orders.db")

CATEGORIES = [
    ("all", "All Watches"),
    ("men", "Men"),
    ("women", "Women"),
    ("children", "Children"),
    ("senior", "Senior Citizen"),
]

COUPONS = {
    "SAVE10": {"type": "percent", "value": 10, "label": "10% off"},
    "WATCH20": {"type": "percent", "value": 20, "label": "20% off"},
    "FLAT500": {"type": "flat", "value": 500, "label": "Rs. 500 off"},
}

WATCHES = [
    {
        "id": "men-1", "name": "Titan Neo Analog Black Dial Men's Watch", "brand": "Titan",
        "category": "men", "price": 2499, "mrp": 3295, "rating": 4.5, "reviews": 1284,
        "badge": "Best Seller", "color": "#1f2937", "dial": "#111827", "strap": "#374151",
        "delivery": "FREE Delivery by Tomorrow", "spec": "Stainless Steel Strap • 50m Water Resistant"
    },
    {
        "id": "men-2", "name": "Fossil Grant Chronograph Brown Leather Watch", "brand": "Fossil",
        "category": "men", "price": 6995, "mrp": 9995, "rating": 4.7, "reviews": 842,
        "badge": "Prime Pick", "color": "#78350f", "dial": "#f3f4f6", "strap": "#92400e",
        "delivery": "FREE Delivery by Tomorrow", "spec": "Chronograph • Genuine Leather • Roman Numerals"
    },
    {
        "id": "men-3", "name": "Casio G-Shock Digital Sports Shock-Resistant Watch", "brand": "Casio",
        "category": "men", "price": 5495, "mrp": 6495, "rating": 4.8, "reviews": 3102,
        "badge": "Top Rated", "color": "#064e3b", "dial": "#0f172a", "strap": "#1e293b",
        "delivery": "FREE Delivery in 2 days", "spec": "200m Water Resistant • LED Backlight • Alarm"
    },
    {
        "id": "women-1", "name": "Michael Kors Rose Gold Slim Analog Women's Watch", "brand": "Michael Kors",
        "category": "women", "price": 8499, "mrp": 11995, "rating": 4.6, "reviews": 619,
        "badge": "Best Seller", "color": "#be185d", "dial": "#fff1f2", "strap": "#e11d48",
        "delivery": "FREE Delivery by Tomorrow", "spec": "Rose Gold Tone • Mineral Glass • 36mm Dial"
    },
    {
        "id": "women-2", "name": "Fastrack Minimalist Mesh Strap Women's Watch", "brand": "Fastrack",
        "category": "women", "price": 1799, "mrp": 2495, "rating": 4.3, "reviews": 940,
        "badge": "Great Value", "color": "#7c3aed", "dial": "#f5f3ff", "strap": "#6d28d9",
        "delivery": "FREE Delivery by Tomorrow", "spec": "Magnetic Mesh • Lightweight Alloy • 34mm"
    },
    {
        "id": "women-3", "name": "Daniel Wellington Petite Pearl Dial Watch", "brand": "Daniel Wellington",
        "category": "women", "price": 9999, "mrp": 12999, "rating": 4.7, "reviews": 412,
        "badge": "Prime Pick", "color": "#b45309", "dial": "#fefce8", "strap": "#d97706",
        "delivery": "FREE Delivery in 2 days", "spec": "Japanese Quartz • Ultra-thin Case • 32mm"
    },
    {
        "id": "kids-1", "name": "Zoop Digital Superhero Waterproof Kids Watch", "brand": "Zoop by Titan",
        "category": "children", "price": 799, "mrp": 1195, "rating": 4.6, "reviews": 1520,
        "badge": "Best Seller", "color": "#2563eb", "dial": "#dbeafe", "strap": "#1d4ed8",
        "delivery": "FREE Delivery by Tomorrow", "spec": "Soft Silicone • Shockproof • Ages 5-12"
    },
    {
        "id": "kids-2", "name": "Casio Youth Pastel Pink Digital Watch for Kids", "brand": "Casio",
        "category": "children", "price": 1095, "mrp": 1395, "rating": 4.5, "reviews": 688,
        "badge": "Parent's Choice", "color": "#db2777", "dial": "#fce7f3", "strap": "#ec4899",
        "delivery": "FREE Delivery by Tomorrow", "spec": "Easy-Read LCD • Stopwatch • Water Resistant"
    },
    {
        "id": "kids-3", "name": "Fastrack Pop Glow-in-Dark Kids Analog Watch", "brand": "Fastrack",
        "category": "children", "price": 649, "mrp": 995, "rating": 4.2, "reviews": 405,
        "badge": "Great Value", "color": "#059669", "dial": "#d1fae5", "strap": "#10b981",
        "delivery": "FREE Delivery in 2 days", "spec": "Glow Hands • Comfortable Strap • Ages 6-14"
    },
    {
        "id": "senior-1", "name": "Timex Easy Reader Big-Number Expansion Watch", "brand": "Timex",
        "category": "senior", "price": 2195, "mrp": 2895, "rating": 4.8, "reviews": 2140,
        "badge": "Best Seller", "color": "#334155", "dial": "#ffffff", "strap": "#64748b",
        "delivery": "FREE Delivery by Tomorrow", "spec": "Extra-Large Numerals • INDIGLO Light • Easy Stretch Band"
    },
    {
        "id": "senior-2", "name": "Titan Classic High-Contrast Date & Day Watch", "brand": "Titan",
        "category": "senior", "price": 1899, "mrp": 2495, "rating": 4.6, "reviews": 730,
        "badge": "Easy Read", "color": "#0f766e", "dial": "#f8fafc", "strap": "#475569",
        "delivery": "FREE Delivery by Tomorrow", "spec": "Bold Black Hands • Day-Date Window • Soft Leather"
    },
    {
        "id": "senior-3", "name": "Casio Talking Time & Alarm Digital Watch", "brand": "Casio",
        "category": "senior", "price": 2599, "mrp": 3295, "rating": 4.5, "reviews": 389,
        "badge": "Top Rated", "color": "#4338ca", "dial": "#eef2ff", "strap": "#3730a3",
        "delivery": "FREE Delivery in 2 days", "spec": "Large Digits • Loud Daily Alarm • One-Touch Light"
    },
]

WATCH_MAP = {w["id"]: w for w in WATCHES}


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                address TEXT NOT NULL,
                items_json TEXT NOT NULL,
                subtotal INTEGER NOT NULL,
                discount INTEGER NOT NULL,
                coupon_code TEXT,
                total_paid INTEGER NOT NULL,
                payment_method TEXT NOT NULL,
                payment_ref TEXT,
                created_at TEXT NOT NULL
            )
        """)
        conn.commit()


def get_cart():
    return session.get("cart", {})


def get_cart_count():
    return sum(get_cart().values())


def build_cart_items():
    cart = get_cart()
    items = []
    subtotal = 0
    for wid, qty in cart.items():
        watch = WATCH_MAP.get(wid)
        if not watch:
            continue
        line_total = watch["price"] * qty
        subtotal += line_total
        items.append({"watch": watch, "qty": qty, "line_total": line_total})
    return items, subtotal


def calc_discount(subtotal, code):
    code = (code or "").strip().upper()
    info = COUPONS.get(code)
    if not info:
        return 0, ""
    if info["type"] == "percent":
        return int(round(subtotal * info["value"] / 100)), code
    return min(info["value"], subtotal), code


def filter_and_sort(watches, q="", sort="featured"):
    if q:
        ql = q.lower()
        watches = [w for w in watches if ql in w["name"].lower() or ql in w["brand"].lower() or ql in w["spec"].lower()]
    if sort == "price_asc":
        watches = sorted(watches, key=lambda w: w["price"])
    elif sort == "price_desc":
        watches = sorted(watches, key=lambda w: w["price"], reverse=True)
    elif sort == "rating":
        watches = sorted(watches, key=lambda w: (w["rating"], w["reviews"]), reverse=True)
    return watches


@app.context_processor
def inject_globals():
    return {
        "categories": CATEGORIES,
        "cart_count": get_cart_count(),
    }


@app.route("/")
def index():
    q = request.args.get("q", "").strip()
    sort = request.args.get("sort", "featured")
    items = filter_and_sort(WATCHES, q=q, sort=sort)
    return render_template("index.html", watches=items, active_cat="all", q=q, sort=sort)


@app.route("/category/<cat>")
def category(cat):
    cat = cat.lower()
    if cat == "all":
        return redirect(url_for("index", q=request.args.get("q", ""), sort=request.args.get("sort", "featured")))
    valid_cats = {c[0]: c[1] for c in CATEGORIES}
    if cat not in valid_cats:
        return redirect(url_for("index"))
    q = request.args.get("q", "").strip()
    sort = request.args.get("sort", "featured")
    filtered = [w for w in WATCHES if w["category"] == cat]
    filtered = filter_and_sort(filtered, q=q, sort=sort)
    return render_template(
        "category.html",
        watches=filtered,
        active_cat=cat,
        category_title=valid_cats[cat],
        q=q,
        sort=sort,
    )


@app.route("/api/cart", methods=["POST"])
def add_to_cart():
    data = request.get_json(silent=True) or request.form
    wid = data.get("watch_id")
    qty = int(data.get("qty", 1) or 1)
    if wid not in WATCH_MAP or qty < 1:
        return jsonify({"error": "Invalid watch or quantity"}), 400
    cart = get_cart()
    cart[wid] = cart.get(wid, 0) + qty
    session["cart"] = cart
    session.modified = True
    if request.is_json:
        return jsonify({"ok": True, "cart_count": get_cart_count()})
    return redirect(request.referrer or url_for("cart_page"))


@app.route("/cart/update", methods=["POST"])
def update_cart():
    wid = request.form.get("watch_id")
    action = request.form.get("action")
    cart = get_cart()
    if wid in cart:
        if action == "inc":
            cart[wid] += 1
        elif action == "dec":
            cart[wid] -= 1
            if cart[wid] <= 0:
                del cart[wid]
        elif action == "remove":
            del cart[wid]
        session["cart"] = cart
        session.modified = True
    return redirect(url_for("cart_page"))


@app.route("/cart")
def cart_page():
    items, subtotal = build_cart_items()
    return render_template("cart.html", items=items, subtotal=subtotal, active_cat="")


@app.route("/payment", methods=["GET", "POST"])
def payment():
    items, subtotal = build_cart_items()
    if not items:
        return redirect(url_for("cart_page"))

    coupon_code = request.values.get("coupon_code", "").strip().upper()
    discount, applied_code = calc_discount(subtotal, coupon_code)
    coupon_msg = ""
    if coupon_code and not applied_code:
        coupon_msg = f"Invalid coupon '{coupon_code}'. Try SAVE10, WATCH20, or FLAT500."
    elif applied_code:
        coupon_msg = f"Coupon {applied_code} applied ({COUPONS[applied_code]['label']})!"

    total = max(subtotal - discount, 0)

    if request.method == "POST" and request.form.get("action") == "pay":
        customer_name = request.form.get("customer_name", "").strip()
        address = request.form.get("address", "").strip()
        payment_method = request.form.get("payment_method", "").strip()
        payment_ref = request.form.get("payment_ref", "").strip()
        if not customer_name or not address or not payment_method:
            return render_template(
                "payment.html", items=items, subtotal=subtotal, discount=discount,
                applied_code=applied_code, coupon_code=coupon_code, coupon_msg=coupon_msg,
                total=total, error="Please fill name, address, and choose a payment method.", active_cat=""
            )
        summary_items = [
            {"id": i["watch"]["id"], "name": i["watch"]["name"], "qty": i["qty"], "price": i["watch"]["price"]}
            for i in items
        ]
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute("""
                INSERT INTO orders (customer_name, address, items_json, subtotal, discount, coupon_code, total_paid, payment_method, payment_ref, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                customer_name, address, json.dumps(summary_items),
                subtotal, discount, applied_code, total,
                payment_method, payment_ref or "N/A",
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))
            conn.commit()
        session["cart"] = {}
        session.modified = True
        return redirect(url_for("orders"))

    return render_template(
        "payment.html", items=items, subtotal=subtotal, discount=discount,
        applied_code=applied_code, coupon_code=coupon_code, coupon_msg=coupon_msg,
        total=total, error="", active_cat=""
    )


@app.route("/orders")
def orders():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
    parsed = []
    for r in rows:
        d = dict(r)
        d["items"] = json.loads(d["items_json"])
        parsed.append(d)
    return render_template("orders.html", orders=parsed, active_cat="")


@app.route("/api/orders")
def api_orders():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
    return jsonify([dict(r) for r in rows])


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

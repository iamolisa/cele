from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from datetime import datetime
import uuid
import json
import os

app = Flask(__name__)
app.secret_key = "celestial-secret-key-change-in-production"

# ─────────────────────────────────────────────
# In-memory data stores (replace with DB later)
# ─────────────────────────────────────────────

SERVICES = [
    {"id": "1", "title": "Celestial Tarot Reading",          "description": "Unlock the messages the universe has for you through a deeply intuitive tarot reading. Gain clarity on love, career, and your spiritual path.", "duration": "60 min",  "price": 120, "icon": "✨"},
    {"id": "2", "title": "Astrology Birth Chart Analysis",   "description": "Discover the cosmic blueprint of your soul. A detailed analysis of your natal chart revealing your life purpose and karmic lessons.",           "duration": "90 min",  "price": 180, "icon": "🌙"},
    {"id": "3", "title": "Energy Healing & Chakra Alignment","description": "Restore balance and harmony to your energy centers. Release blockages and awaken your inner power through sacred healing techniques.",    "duration": "75 min",  "price": 150, "icon": "🔮"},
    {"id": "4", "title": "Spiritual Life Coaching",          "description": "Navigate life transitions with celestial guidance. Align your actions with your higher self and manifest your soul's deepest desires.",       "duration": "60 min",  "price": 140, "icon": "⭐"},
    {"id": "5", "title": "Past Life Regression",             "description": "Journey through time to uncover past life memories. Heal karmic patterns and understand the soul contracts shaping your present.",             "duration": "120 min", "price": 250, "icon": "🌟"},
    {"id": "6", "title": "Meditation & Mindfulness Session", "description": "Enter a sacred space of stillness. Guided meditation to connect with your higher self and experience profound inner peace.",                 "duration": "45 min",  "price": 80,  "icon": "🧘"},
]

BOOKINGS = [
    {"id": "BK-001", "clientName": "Emily Johnson",   "email": "emily@example.com",   "serviceId": "1", "serviceName": "Celestial Tarot Reading",          "date": "2026-03-10", "time": "10:00", "paymentStatus": "paid",    "status": "upcoming",   "createdAt": "2026-03-01T10:30:00Z"},
    {"id": "BK-002", "clientName": "Michael Chen",    "email": "michael@example.com", "serviceId": "2", "serviceName": "Astrology Birth Chart Analysis",   "date": "2026-03-12", "time": "14:00", "paymentStatus": "pending", "status": "upcoming",   "createdAt": "2026-03-02T08:15:00Z"},
    {"id": "BK-003", "clientName": "Luna Rivera",     "email": "luna@example.com",    "serviceId": "3", "serviceName": "Energy Healing & Chakra Alignment","date": "2026-03-05", "time": "11:00", "paymentStatus": "paid",    "status": "completed",  "createdAt": "2026-02-28T16:45:00Z"},
    {"id": "BK-004", "clientName": "David Kim",       "email": "david@example.com",   "serviceId": "5", "serviceName": "Past Life Regression",             "date": "2026-03-15", "time": "09:00", "paymentStatus": "paid",    "status": "upcoming",   "createdAt": "2026-03-03T11:20:00Z"},
    {"id": "BK-005", "clientName": "Sophia Williams", "email": "sophia@example.com",  "serviceId": "4", "serviceName": "Spiritual Life Coaching",          "date": "2026-03-08", "time": "16:00", "paymentStatus": "failed",  "status": "cancelled",  "createdAt": "2026-03-01T09:00:00Z"},
]

SUBSCRIBERS = []
CONTACTS    = []

ADMIN_EMAIL    = "admin@celestiallight.com"
ADMIN_PASSWORD = "admin123"


# ─────────────────────────────────────────────
# Page Routes
# ─────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html", services=SERVICES[:3])

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/services")
def services():
    return render_template("services.html", services=SERVICES)

@app.route("/booking")
def booking():
    service_id = request.args.get("service", "")
    return render_template("booking.html", services=SERVICES, preselected=service_id)

@app.route("/success")
def success():
    return render_template("success.html")

@app.route("/contact")
def contact():
    return render_template("contact.html")

@app.route("/admin")
def admin_login():
    return render_template("admin_login.html")

@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))
    return render_template("admin_dashboard.html")


# ─────────────────────────────────────────────
# API Endpoints
# ─────────────────────────────────────────────

@app.route("/api/booking", methods=["POST"])
def create_booking():
    data = request.get_json()
    required = ["name", "email", "serviceId", "date", "time"]
    if not all(data.get(f) for f in required):
        return jsonify({"error": "All fields are required"}), 400

    service = next((s for s in SERVICES if s["id"] == data["serviceId"]), None)
    if not service:
        return jsonify({"error": "Invalid service"}), 400

    booking = {
        "id":            f"BK-{str(uuid.uuid4())[:6].upper()}",
        "clientName":    data["name"],
        "email":         data["email"],
        "serviceId":     data["serviceId"],
        "serviceName":   service["title"],
        "date":          data["date"],
        "time":          data["time"],
        "paymentStatus": "pending",
        "status":        "upcoming",
        "createdAt":     datetime.utcnow().isoformat() + "Z",
    }
    BOOKINGS.append(booking)
    return jsonify({"success": True, "bookingId": booking["id"]}), 201


@app.route("/api/newsletter", methods=["POST"])
def newsletter():
    data = request.get_json()
    email = data.get("email", "").strip()
    if not email:
        return jsonify({"error": "Email required"}), 400
    if email in SUBSCRIBERS:
        return jsonify({"error": "Already subscribed"}), 400
    SUBSCRIBERS.append(email)
    return jsonify({"success": True}), 200


@app.route("/api/contact", methods=["POST"])
def contact_submit():
    data = request.get_json()
    required = ["name", "email", "message"]
    if not all(data.get(f) for f in required):
        return jsonify({"error": "All fields required"}), 400
    CONTACTS.append({**data, "createdAt": datetime.utcnow().isoformat() + "Z"})
    return jsonify({"success": True}), 200


@app.route("/api/admin/login", methods=["POST"])
def admin_login_api():
    data = request.get_json()
    if data.get("email") == ADMIN_EMAIL and data.get("password") == ADMIN_PASSWORD:
        session["admin"] = True
        return jsonify({"success": True}), 200
    return jsonify({"error": "Invalid credentials"}), 401


@app.route("/api/admin/logout", methods=["POST"])
def admin_logout():
    session.pop("admin", None)
    return jsonify({"success": True}), 200


@app.route("/api/admin/bookings")
def get_bookings():
    if not session.get("admin"):
        return jsonify({"error": "Unauthorized"}), 401
    return jsonify(BOOKINGS), 200


@app.route("/api/admin/bookings/<booking_id>/complete", methods=["PATCH"])
def complete_booking(booking_id):
    if not session.get("admin"):
        return jsonify({"error": "Unauthorized"}), 401
    for b in BOOKINGS:
        if b["id"] == booking_id:
            b["status"] = "completed"
            return jsonify({"success": True}), 200
    return jsonify({"error": "Not found"}), 404


@app.route("/api/admin/bookings/<booking_id>", methods=["DELETE"])
def delete_booking(booking_id):
    if not session.get("admin"):
        return jsonify({"error": "Unauthorized"}), 401
    global BOOKINGS
    BOOKINGS = [b for b in BOOKINGS if b["id"] != booking_id]
    return jsonify({"success": True}), 200


if __name__ == "__main__":
    app.run(debug=True, port=5000)

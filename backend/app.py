from flask import Flask, request, jsonify
from flask_cors import CORS
from classifier import classify
from sla import get_sla_status, check_escalation
from duplicate import check_duplicate, check_false_complaint
from emailer import (email_complaint_submitted, email_authority_new_complaint,
                     email_status_updated)
import database as db
import base64, os

app   = Flask(__name__)
CORS(app)
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ─── AUTH ─────────────────────────────────────────────────────────────────────

@app.route("/api/login", methods=["POST"])
def login():
    data     = request.json
    role     = data.get("role")
    users    = db.STUDENTS if role == "student" else db.AUTHORITIES
    user     = next((u for u in users
                     if u["email"]    == data.get("email")
                     and u["password"] == data.get("password")), None)
    if not user:
        return jsonify({"error": "Invalid credentials"}), 401
    return jsonify({"user": user, "role": role}), 200


# ─── SUBMIT COMPLAINT ─────────────────────────────────────────────────────────

@app.route("/api/complaints", methods=["POST"])
def submit_complaint():
    # Handle multipart form (for file uploads)
    text        = request.form.get("text", "")
    student_id  = request.form.get("student_id")
    student_name= request.form.get("student_name")

    if not text.strip():
        return jsonify({"error": "Complaint text is required"}), 400

    # Step 1 — False complaint check
    false_check = check_false_complaint(text)
    if false_check["is_false"] and false_check["confidence"] > 80:
        return jsonify({
            "error":    "flagged",
            "reason":   false_check["reason"],
            "confidence": false_check["confidence"]
        }), 422

    # Step 2 — Duplicate check
    dup_check = check_duplicate(text, db.complaints)

    # Step 3 — Classify (OpenAI + HuggingFace)
    classification = classify(text)

    # Step 4 — Handle file attachments (images/videos)
    attachments = []
    files = request.files.getlist("attachments")
    for f in files:
        if f and f.filename:
            safe_name = f"{db.generate_id()}_{f.filename}"
            save_path = os.path.join(UPLOAD_FOLDER, safe_name)
            f.save(save_path)
            attachments.append({
                "filename": safe_name,
                "original": f.filename,
                "type":     f.content_type,
                "url":      f"/api/uploads/{safe_name}"
            })

    # Step 5 — Build complaint object
    new_complaint = {
        "id":            db.generate_id(),
        "student_id":    student_id,
        "student_name":  student_name,
        "text":          text,
        "department":    classification["department"],
        "priority":      classification["priority"],
        "sla_due_date":  classification["sla_due_date"],
        "policy":        classification["policy"],
        "sentiment":     classification["sentiment"],
        "status":        "Pending",
        "escalated":     False,
        "is_false":      False,
        "is_duplicate":  dup_check["is_duplicate"],
        "duplicate_of":  dup_check.get("matched_id"),
        "attachments":   attachments,
        "date":          db.get_today(),
    }
    db.complaints.append(new_complaint)

    # Step 6 — Send email notifications
    student   = db.find_student(student_id)
    authority = db.find_authority_by_dept(classification["department"])

    if student:
        email_complaint_submitted(
            student["email"], student["name"],
            new_complaint["id"], classification["department"],
            classification["priority"], classification["sla_due_date"],
            classification["policy"]
        )
    if authority:
        email_authority_new_complaint(
            authority["email"], authority["name"],
            new_complaint["id"], student_name, text,
            classification["priority"], classification["sla_due_date"],
            classification["sentiment"]["emotion_label"]
        )

    return jsonify(new_complaint), 201


# ─── GET COMPLAINTS ───────────────────────────────────────────────────────────

@app.route("/api/complaints", methods=["GET"])
def get_complaints():
    student_id = request.args.get("student_id")
    department = request.args.get("department")
    result     = db.complaints

    if student_id:
        result = [c for c in result if c["student_id"] == student_id]
    if department:
        result = [c for c in result if c["department"] == department]

    enriched = []
    for c in result:
        copy = dict(c)
        if c.get("sla_due_date"):
            copy["sla_status"] = get_sla_status(
                c["priority"], c["sla_due_date"], c["status"]
            )
        enriched.append(copy)

    return jsonify(enriched), 200


# ─── UPDATE STATUS ────────────────────────────────────────────────────────────

@app.route("/api/complaints/<complaint_id>", methods=["PATCH"])
def update_status(complaint_id):
    data       = request.json
    new_status = data.get("status")
    complaint  = next((c for c in db.complaints if c["id"] == complaint_id), None)

    if not complaint:
        return jsonify({"error": "Not found"}), 404

    complaint["status"] = new_status

    # Send status update email to student
    student = db.find_student(complaint["student_id"])
    if student:
        email_status_updated(
            student["email"], student["name"],
            complaint_id, new_status, complaint["department"]
        )

    return jsonify(complaint), 200


# ─── FLAG FALSE COMPLAINT ─────────────────────────────────────────────────────

@app.route("/api/complaints/<complaint_id>/flag", methods=["PATCH"])
def flag_complaint(complaint_id):
    complaint = next((c for c in db.complaints if c["id"] == complaint_id), None)
    if not complaint:
        return jsonify({"error": "Not found"}), 404
    complaint["is_false"] = True
    complaint["status"]   = "Flagged"
    return jsonify(complaint), 200


# ─── ESCALATION ───────────────────────────────────────────────────────────────

@app.route("/api/escalate", methods=["POST"])
def escalate():
    ids = check_escalation(db.complaints)
    return jsonify({"escalated_count": len(ids), "escalated_ids": ids}), 200


# ─── STATS ────────────────────────────────────────────────────────────────────

@app.route("/api/stats", methods=["GET"])
def get_stats():
    all_c = db.complaints
    return jsonify({
        "total":       len(all_c),
        "pending":     len([c for c in all_c if c["status"] == "Pending"]),
        "in_progress": len([c for c in all_c if c["status"] == "In Progress"]),
        "resolved":    len([c for c in all_c if c["status"] == "Resolved"]),
        "escalated":   len([c for c in all_c if c.get("escalated")]),
        "flagged":     len([c for c in all_c if c.get("is_false")]),
        "duplicates":  len([c for c in all_c if c.get("is_duplicate")]),
    }), 200


# ─── CLASSIFY PREVIEW ─────────────────────────────────────────────────────────

@app.route("/api/classify", methods=["POST"])
def classify_preview():
    text   = request.json.get("text", "")
    result = classify(text)
    return jsonify(result), 200


# ─── SERVE UPLOADS ────────────────────────────────────────────────────────────

@app.route("/api/uploads/<filename>")
def serve_upload(filename):
    from flask import send_from_directory
    return send_from_directory(UPLOAD_FOLDER, filename)


if __name__ == "__main__":
    app.run(debug=True)
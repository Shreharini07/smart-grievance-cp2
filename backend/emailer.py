import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

GMAIL_USER = os.getenv("GMAIL_USER")
GMAIL_PASS = os.getenv("GMAIL_PASS")


def send_email(to, subject, body):
    """Send HTML email via Gmail SMTP."""
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"]    = f"UniGrieve System <{GMAIL_USER}>"
        msg["To"]      = to
        msg.attach(MIMEText(body, "html"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(GMAIL_USER, GMAIL_PASS)
            server.sendmail(GMAIL_USER, to, msg.as_string())

        print(f"Email sent to {to} ✅")
        return True

    except Exception as e:
        print(f"Email error: {e}")
        return False


def email_complaint_submitted(student_email, student_name,
                               complaint_id, department,
                               priority, sla_due_date, policy):
    send_email(
        to=student_email,
        subject=f"✅ Complaint {complaint_id} Received — UniGrieve",
        body=f"""
        <div style="font-family:Arial,sans-serif;max-width:600px;margin:auto;padding:24px;border:1px solid #e2e8f0;border-radius:12px;">
          <h2 style="color:#1e293b;">🎓 UniGrieve — Complaint Received</h2>
          <p>Dear <b>{student_name}</b>,</p>
          <p>Your complaint has been received and automatically routed.</p>
          <table style="width:100%;border-collapse:collapse;margin:16px 0;">
            <tr><td style="padding:8px;background:#f8fafc;font-weight:bold;">Complaint ID</td><td style="padding:8px;">{complaint_id}</td></tr>
            <tr><td style="padding:8px;background:#f8fafc;font-weight:bold;">Assigned To</td><td style="padding:8px;">{department}</td></tr>
            <tr><td style="padding:8px;background:#f8fafc;font-weight:bold;">Priority</td><td style="padding:8px;">{priority}</td></tr>
            <tr><td style="padding:8px;background:#f8fafc;font-weight:bold;">Expected Resolution</td><td style="padding:8px;">{sla_due_date}</td></tr>
            <tr><td style="padding:8px;background:#f8fafc;font-weight:bold;">Policy</td><td style="padding:8px;">{policy}</td></tr>
          </table>
          <p style="color:#64748b;font-size:13px;">You will be notified when the status is updated.</p>
        </div>"""
    )


def email_authority_new_complaint(authority_email, authority_name,
                                   complaint_id, student_name,
                                   complaint_text, priority,
                                   sla_due_date, emotion):
    send_email(
        to=authority_email,
        subject=f"🚨 New {priority} Priority Complaint — {complaint_id}",
        body=f"""
        <div style="font-family:Arial,sans-serif;max-width:600px;margin:auto;padding:24px;border:1px solid #e2e8f0;border-radius:12px;">
          <h2 style="color:#1e293b;">📋 New Complaint Assigned to You</h2>
          <p>Dear <b>{authority_name}</b>,</p>
          <p>A new complaint has been assigned to your department.</p>
          <table style="width:100%;border-collapse:collapse;margin:16px 0;">
            <tr><td style="padding:8px;background:#f8fafc;font-weight:bold;">Complaint ID</td><td style="padding:8px;">{complaint_id}</td></tr>
            <tr><td style="padding:8px;background:#f8fafc;font-weight:bold;">Student</td><td style="padding:8px;">{student_name}</td></tr>
            <tr><td style="padding:8px;background:#f8fafc;font-weight:bold;">Priority</td><td style="padding:8px;">{priority}</td></tr>
            <tr><td style="padding:8px;background:#f8fafc;font-weight:bold;">Student Emotion</td><td style="padding:8px;">{emotion}</td></tr>
            <tr><td style="padding:8px;background:#f8fafc;font-weight:bold;">SLA Deadline</td><td style="padding:8px;">{sla_due_date}</td></tr>
            <tr><td style="padding:8px;background:#f8fafc;font-weight:bold;">Complaint</td><td style="padding:8px;">{complaint_text}</td></tr>
          </table>
          <p style="color:#ef4444;font-weight:bold;">Please resolve before the SLA deadline.</p>
        </div>"""
    )


def email_status_updated(student_email, student_name,
                          complaint_id, new_status, department):
    color  = {"Resolved": "#10b981", "In Progress": "#3b82f6"}.get(new_status, "#f59e0b")
    send_email(
        to=student_email,
        subject=f"🔔 Complaint {complaint_id} Status Updated — {new_status}",
        body=f"""
        <div style="font-family:Arial,sans-serif;max-width:600px;margin:auto;padding:24px;border:1px solid #e2e8f0;border-radius:12px;">
          <h2 style="color:#1e293b;">🔔 Complaint Status Updated</h2>
          <p>Dear <b>{student_name}</b>,</p>
          <p>Your complaint status has been updated.</p>
          <table style="width:100%;border-collapse:collapse;margin:16px 0;">
            <tr><td style="padding:8px;background:#f8fafc;font-weight:bold;">Complaint ID</td><td style="padding:8px;">{complaint_id}</td></tr>
            <tr><td style="padding:8px;background:#f8fafc;font-weight:bold;">Department</td><td style="padding:8px;">{department}</td></tr>
            <tr><td style="padding:8px;background:#f8fafc;font-weight:bold;">New Status</td>
                <td style="padding:8px;color:{color};font-weight:bold;">{new_status}</td></tr>
          </table>
          <p style="color:#64748b;font-size:13px;">Log in to UniGrieve to view full details.</p>
        </div>"""
    )
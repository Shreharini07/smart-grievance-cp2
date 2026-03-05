from datetime import datetime, timedelta


SLA_DAYS = {
    "High":   1,
    "Medium": 3,
    "Low":    7,
}


RESPONSE_POLICY = {
    "High":   "Critical issue — authority must respond within 1 business day",
    "Medium": "Standard issue — authority must respond within 3 business days",
    "Low":    "Minor issue — authority must respond within 7 business days",
}


def calculate_deadline(priority):
    days     = SLA_DAYS.get(priority, 7)
    due_date = datetime.now() + timedelta(days=days)
    return due_date.strftime("%Y-%m-%d")


def get_sla_status(priority, due_date_str, status):
    if status == "Resolved":
        return {
            "label":         "Resolved on time",
            "color":         "#10b981",
            "days_remaining": None,
            "is_breached":   False,
            "urgency":       "resolved"
        }

    today          = datetime.now()
    due_date       = datetime.strptime(due_date_str, "%Y-%m-%d")
    days_remaining = (due_date - today).days

    if days_remaining < 0:
        return {
            "label":         f"Overdue by {abs(days_remaining)} day(s) ⚠️",
            "color":         "#ef4444",
            "days_remaining": days_remaining,
            "is_breached":   True,
            "urgency":       "overdue"
        }
    elif days_remaining == 0:
        return {
            "label":         "Due Today!",
            "color":         "#f97316",
            "days_remaining": 0,
            "is_breached":   False,
            "urgency":       "critical"
        }
    elif days_remaining <= 1:
        return {
            "label":         f"Due in {days_remaining} day(s)",
            "color":         "#f59e0b",
            "days_remaining": days_remaining,
            "is_breached":   False,
            "urgency":       "warning"
        }
    else:
        return {
            "label":         f"Due in {days_remaining} day(s)",
            "color":         "#10b981",
            "days_remaining": days_remaining,
            "is_breached":   False,
            "urgency":       "normal"
        }


def check_escalation(complaints):
    escalated = []
    for c in complaints:
        if c.get("status") == "Resolved":
            continue
        if not c.get("sla_due_date"):
            continue
        sla = get_sla_status(
            c["priority"], c["sla_due_date"], c["status"]
        )
        if sla["is_breached"] and not c.get("escalated"):
            c["escalated"]  = True
            c["department"] = "General Administration"
            escalated.append(c["id"])
    return escalated
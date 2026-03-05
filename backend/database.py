import uuid
from datetime import date

STUDENTS = [
    {"id": "STU001", "name": "Arjun Sharma",  "email": "arjun@uni.edu",  "password": "student123", "roll": "CS2021001"},
    {"id": "STU002", "name": "Priya Patel",   "email": "priya@uni.edu",  "password": "student123", "roll": "EC2021042"},
]

AUTHORITIES = [
    {"id": "AUTH001", "name": "Dr. Meena Kapoor",  "email": "transport@uni.edu", "password": "auth123", "department": "Transport Department"},
    {"id": "AUTH002", "name": "Mr. Suresh Kumar",  "email": "infra@uni.edu",     "password": "auth123", "department": "Infrastructure Department"},
    {"id": "AUTH003", "name": "Ms. Rekha Iyer",    "email": "finance@uni.edu",   "password": "auth123", "department": "Finance Department"},
    {"id": "AUTH004", "name": "Dr. Ramesh Nair",   "email": "hostel@uni.edu",    "password": "auth123", "department": "Hostel Department"},
    {"id": "AUTH005", "name": "Prof. Anjali Singh", "email": "academic@uni.edu", "password": "auth123", "department": "Academic Department"},
    {"id": "AUTH006", "name": "Admin Office",       "email": "admin@uni.edu",    "password": "auth123", "department": "General Administration"},
]

complaints = [
    {
        "id": "GRV-001", "student_id": "STU001", "student_name": "Arjun Sharma",
        "text": "Hostel room 204 has no hot water for 3 days. This is urgent!",
        "department": "Hostel Department", "status": "Resolved",
        "priority": "High", "sla_due_date": "2025-02-11",
        "policy": "Critical issue — authority must respond within 1 business day",
        "sentiment": {"label": "NEGATIVE", "score": 91.2, "emotion_label": "Angry", "priority_suggestion": "High"},
        "escalated": False, "is_false": False, "is_duplicate": False,
        "duplicate_of": None, "attachments": [], "date": "2025-02-10"
    },
    {
        "id": "GRV-002", "student_id": "STU002", "student_name": "Priya Patel",
        "text": "Bus route 5 is always 30 minutes late. Affects attendance.",
        "department": "Transport Department", "status": "In Progress",
        "priority": "Medium", "sla_due_date": "2025-02-21",
        "policy": "Standard issue — authority must respond within 3 business days",
        "sentiment": {"label": "NEGATIVE", "score": 74.5, "emotion_label": "Frustrated", "priority_suggestion": "Medium"},
        "escalated": False, "is_false": False, "is_duplicate": False,
        "duplicate_of": None, "attachments": [], "date": "2025-02-18"
    },
    {
        "id": "GRV-003", "student_id": "STU001", "student_name": "Arjun Sharma",
        "text": "Scholarship fee payment portal shows error when I try to pay.",
        "department": "Finance Department", "status": "Pending",
        "priority": "Low", "sla_due_date": "2025-03-10",
        "policy": "Minor issue — authority must respond within 7 business days",
        "sentiment": {"label": "NEGATIVE", "score": 55.0, "emotion_label": "Concerned", "priority_suggestion": "Low"},
        "escalated": False, "is_false": False, "is_duplicate": False,
        "duplicate_of": None, "attachments": [], "date": "2025-02-25"
    },
]


def generate_id():
    return f"GRV-{str(uuid.uuid4())[:6].upper()}"

def get_today():
    return str(date.today())

def find_student(student_id):
    return next((s for s in STUDENTS if s["id"] == student_id), None)

def find_authority_by_dept(department):
    return next((a for a in AUTHORITIES if a["department"] == department), None)
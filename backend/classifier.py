import os
import json
from openai import OpenAI
from dotenv import load_dotenv
from sla import calculate_deadline, RESPONSE_POLICY
from sentiment import analyze_sentiment

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

DEPARTMENTS = [
    "Transport Department",
    "Infrastructure Department",
    "Finance Department",
    "Hostel Department",
    "Academic Department",
    "General Administration",
]

PRIORITIES = ["High", "Medium", "Low"]


def classify(text):
    """
    Step 1: HuggingFace analyzes emotion/sentiment
    Step 2: OpenAI classifies department + confirms priority
    Step 3: SLA deadline calculated
    Returns full classification dict
    """
    # Step 1 — Sentiment analysis (local HuggingFace)
    sentiment = analyze_sentiment(text)

    # Step 2 — OpenAI classification
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {
                    "role": "system",
                    "content": f"""You are a university grievance classifier.
The student's emotional tone has been analyzed as: {sentiment['emotion_label']} 
(Sentiment: {sentiment['label']} at {sentiment['score']}% confidence)
The suggested priority based on emotion is: {sentiment['priority_suggestion']}

Now classify the complaint and assign final priority considering BOTH the content AND emotional tone.

Departments:
- Transport Department (bus, vehicle, route, driver, travel, shuttle)
- Infrastructure Department (electricity, water, wifi, maintenance, facility, repair)
- Finance Department (fee, payment, scholarship, refund, dues, money, charges)
- Hostel Department (hostel, room, dormitory, warden, mess, canteen)
- Academic Department (exam, result, marks, grade, faculty, professor, course)
- General Administration (anything else)

Priority levels:
- High: Safety/emergency issues OR very angry/frustrated student
- Medium: Regular problems affecting daily life
- Low: Minor inconveniences

Reply ONLY with valid JSON:
{{"department": "...", "priority": "High/Medium/Low"}}"""
                },
                {
                    "role": "user",
                    "content": f"Classify: {text}"
                }
            ],
            max_tokens=50,
            temperature=0,
        )

        raw    = response.choices[0].message.content.strip()
        raw    = raw.replace("json", "").replace("", "").strip()
        result = json.loads(raw)

        department = result.get("department", "General Administration")
        priority   = result.get("priority", sentiment["priority_suggestion"])

        if department not in DEPARTMENTS:
            department = "General Administration"
        if priority not in PRIORITIES:
            priority = sentiment["priority_suggestion"]

    except Exception as e:
        print(f"OpenAI classify error: {e}")
        department = "General Administration"
        priority   = sentiment["priority_suggestion"]

    due_date = calculate_deadline(priority)
    policy   = RESPONSE_POLICY[priority]

    return {
        "department":    department,
        "priority":      priority,
        "sla_due_date":  due_date,
        "policy":        policy,
        "sentiment":     sentiment,
    }
import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def check_duplicate(new_text, existing_complaints):
    """
    Uses OpenAI to check if new complaint is similar to existing ones.
    Returns: {
        "is_duplicate": True/False,
        "matched_id": "GRV-001" or None,
        "similarity_score": 0-100
    }
    """
    # Only check against pending/in-progress complaints
    active = [
        c for c in existing_complaints
        if c["status"] != "Resolved" and not c.get("is_false")
    ]

    if not active:
        return {"is_duplicate": False, "matched_id": None, "similarity_score": 0}

    # Build summary of existing complaints for OpenAI
    existing_summary = "\n".join([
        f"ID: {c['id']} | Dept: {c['department']} | Text: {c['text'][:100]}"
        for c in active[:10]  # check against last 10 active complaints
    ])

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {
                    "role": "system",
                    "content": """You are a duplicate complaint detector.
Compare the new complaint against existing ones.
Reply ONLY with JSON in this format:
{"is_duplicate": true/false, "matched_id": "GRV-XXX or null", "similarity_score": 0-100}
A complaint is duplicate if it describes the same issue in the same location/context.
Similar wording alone is not enough — the core issue must be the same."""
                },
                {
                    "role": "user",
                    "content": f"""New complaint: {new_text}

Existing complaints:
{existing_summary}

Is the new complaint a duplicate of any existing one?"""
                }
            ],
            max_tokens=60,
            temperature=0,
        )

        raw    = response.choices[0].message.content.strip()
        raw    = raw.replace("json", "").replace("", "").strip()
        result = json.loads(raw)
        return result

    except Exception as e:
        print(f"Duplicate check error: {e}")
        return {"is_duplicate": False, "matched_id": None, "similarity_score": 0}


def check_false_complaint(text):
    """
    Uses OpenAI to detect if complaint is spam, vague, or fake.
    Returns: {
        "is_false": True/False,
        "reason": "explanation"
        "confidence": 0-100
    }
    """
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {
                    "role": "system",
                    "content": """You are a complaint validator for a university grievance system.
Detect if a complaint is:
- Spam or gibberish (random letters, nonsense)
- Too vague to act on (e.g. "everything is bad")
- Clearly fake or testing (e.g. "test test test")
- Abusive or irrelevant to university matters

Reply ONLY with JSON:
{"is_false": true/false, "reason": "short explanation", "confidence": 0-100}

Be lenient — only flag clearly invalid complaints, not just poorly written ones."""
                },
                {
                    "role": "user",
                    "content": f"Validate this complaint: {text}"
                }
            ],
            max_tokens=80,
            temperature=0,
        )

        raw    = response.choices[0].message.content.strip()
        raw    = raw.replace("json", "").replace("", "").strip()
        result = json.loads(raw)
        return result

    except Exception as e:
        print(f"False complaint check error: {e}")
        return {"is_false": False, "reason": "", "confidence": 0}
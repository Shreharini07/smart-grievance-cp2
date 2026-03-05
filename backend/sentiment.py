from transformers import pipeline


print("Loading sentiment model... (first time may take 1-2 minutes)")
sentiment_pipeline = pipeline(
    "sentiment-analysis",
    model="distilbert-base-uncased-finetuned-sst-2-english"
)
print("Sentiment model ready ✅")


def analyze_sentiment(text):
    """
    Analyzes emotional tone of complaint text.
    Returns: {
        "label": "NEGATIVE" or "POSITIVE",
        "score": 0.0 to 1.0,
        "priority_suggestion": "High" / "Medium" / "Low",
        "emotion_label": "Angry" / "Frustrated" / "Neutral" / "Satisfied"
    }
    """
    try:
        
        result = sentiment_pipeline(text[:512])[0]
        label = result["label"]    
        score = result["score"]    
        
        if label == "NEGATIVE":
            if score > 0.90:
                priority = "High"
                emotion  = "Angry"
            elif score > 0.70:
                priority = "Medium"
                emotion  = "Frustrated"
            else:
                priority = "Low"
                emotion  = "Concerned"
        else:
            priority = "Low"
            emotion  = "Neutral"

        return {
            "label":              label,
            "score":              round(score * 100, 1),
            "priority_suggestion": priority,
            "emotion_label":      emotion
        }

    except Exception as e:
        print(f"Sentiment error: {e}")
        return {
            "label":              "NEGATIVE",
            "score":              50.0,
            "priority_suggestion": "Medium",
            "emotion_label":      "Concerned"
        }


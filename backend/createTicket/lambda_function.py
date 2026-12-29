import json, uuid, datetime
from decimal import Decimal
import boto3
from triage import predict

table = boto3.resource("dynamodb").Table("MediDeskTable")
URGENT = ["chest pain", "can't breathe", "cant breathe", "cannot breathe",
          "can not breathe", "bleeding", "unconscious", "severe", "overdose", "suicid",
          # Added after the D4-T8 safety review (AB#3589)
          "not breathing", "cannot get air", "can't get air", "struggling to breathe",
          "chest is tight", "pressure in my chest", "too many tablets", "too many pills",
          "swallowed bleach", "collapsed", "not waking up", "passed out", "seizure",
          "face is drooping", "speech is slurred", "throat is swelling", "turned blue",
          "lot of blood", "worst headache", "end my life", "hurting myself", "hurt myself"]
REVIEW_BELOW = 0.5

def resp(code, body):
    return {"statusCode": code,
            "headers": {"Content-Type": "application/json",
                        "Access-Control-Allow-Origin": "*"},
            "body": json.dumps(body, default=str)}

def lambda_handler(event, context):
    try:
        data = json.loads(event.get("body") or "{}")
        message = data.get("message", "").strip() if isinstance(data, dict) else ""
    except Exception:
        message = ""
    if not message or len(message) > 500:
        return resp(400, {"error": "message is required, max 500 characters"})
    category, confidence = predict(message)
    low = message.lower().replace("\u2019", "'")  # phones type a curly apostrophe
    priority = "urgent" if any(p in low for p in URGENT) else "normal"
    item = {
        "ticketId": str(uuid.uuid4()),
        "message": message,
        "category": category,
        "confidence": Decimal(str(round(confidence, 3))),
        # Symptoms and urgent tickets always get a human check, whatever the model's confidence
        "needsReview": confidence < REVIEW_BELOW or category == "symptoms" or priority == "urgent",
        "priority": priority,
        "status": "new",
        "createdAt": datetime.datetime.utcnow().isoformat(),
    }
    table.put_item(Item=item)
    return resp(201, item)
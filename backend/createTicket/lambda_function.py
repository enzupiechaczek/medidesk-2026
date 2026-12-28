import json, uuid, datetime
from decimal import Decimal
import boto3
from triage import predict

table = boto3.resource("dynamodb").Table("MediDeskTable")
H = {"Access-Control-Allow-Origin": "*", "Content-Type": "application/json"}

URGENT = [
    "chest pain",
    "can't breathe",
    "cannot breathe",
    "cant breathe",
    "can not breathe",
    "bleeding",
    "unconscious",
    "severe",
    "overdose",
    "suicid",
]
REVIEW_BELOW = 0.5


def resp(code, body):
    return {"statusCode": code, "headers": H, "body": json.dumps(body, default=str)}


def lambda_handler(event, context):
    try:
        data = json.loads(event.get("body") or "{}")
        message = data.get("message", "").strip() if isinstance(data, dict) else ""
    except Exception:
        message = ""
    if not message or len(message) > 500:
        return resp(400, {"error": "message is required, max 500 characters"})
    category, confidence = predict(message)
    # phones type a curly apostrophe, which would miss "can't breathe"
    low = message.lower().replace("\u2019", "'")
    priority = "urgent" if any(p in low for p in URGENT) else "normal"
    item = {
        "ticketId": str(uuid.uuid4()),
        "message": message,
        "category": category,
        "confidence": Decimal(str(round(confidence, 3))),
        "needsReview": confidence < REVIEW_BELOW,
        "priority": priority,
        "status": "open",
        "createdAt": datetime.datetime.utcnow().isoformat(),
    }
    table.put_item(Item=item)
    return resp(201, item)

import json, uuid, datetime, boto3

table = boto3.resource("dynamodb").Table("MediDeskTable")
H = {"Access-Control-Allow-Origin": "*", "Content-Type": "application/json"}
URGENT = ["chest pain", "cannot breathe", "can't breathe", "cant breathe",
          "can not breathe", "bleeding", "unconscious", "severe"]

def resp(code, body):
    return {"statusCode": code, "headers": H, "body": json.dumps(body)}

def lambda_handler(event, context):
    try:
        body = json.loads(event.get("body") or "{}")
    except Exception:
        body = {}
    msg = str(body.get("message", "")).strip()
    if not msg or len(msg) > 500:
        return resp(400, {"error": "message is required, max 500 characters"})
    low = msg.lower()
    item = {"ticketId": str(uuid.uuid4()), "message": msg, "category": "general",
            "confidence": 0,
            "priority": "urgent" if any(w in low for w in URGENT) else "normal",
            "status": "new",
            "createdAt": datetime.datetime.utcnow().isoformat() + "Z"}
    table.put_item(Item=item)
    return resp(201, item)

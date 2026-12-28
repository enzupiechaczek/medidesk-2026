import json, boto3
from botocore.exceptions import ClientError

table = boto3.resource("dynamodb").Table("MediDeskTable")
H = {"Access-Control-Allow-Origin": "*", "Content-Type": "application/json"}
STATUSES = ["new", "in_progress", "resolved"]

def resp(code, body):
    return {"statusCode": code, "headers": H, "body": json.dumps(body, default=str)}

def lambda_handler(event, context):
    ticket_id = (event.get("pathParameters") or {}).get("ticketId")
    if not ticket_id:
        return resp(400, {"error": "ticketId is required"})
    try:
        body = json.loads(event.get("body") or "{}")
    except Exception:
        body = {}
    status = body.get("status")
    if status not in STATUSES:
        return resp(400, {"error": "status must be one of " + ", ".join(STATUSES)})
    try:
        out = table.update_item(
            Key={"ticketId": ticket_id},
            UpdateExpression="SET #s = :s",
            ConditionExpression="attribute_exists(ticketId)",
            ExpressionAttributeNames={"#s": "status"},
            ExpressionAttributeValues={":s": status},
            ReturnValues="ALL_NEW")
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            return resp(404, {"error": "ticket not found"})
        raise
    return resp(200, out["Attributes"])

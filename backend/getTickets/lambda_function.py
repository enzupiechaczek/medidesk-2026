import json, boto3

table = boto3.resource("dynamodb").Table("MediDeskTable")
H = {"Access-Control-Allow-Origin": "*", "Content-Type": "application/json"}

def lambda_handler(event, context):
    items = table.scan().get("Items", [])
    items.sort(key=lambda i: i.get("createdAt", ""), reverse=True)
    return {"statusCode": 200, "headers": H, "body": json.dumps(items, default=str)}

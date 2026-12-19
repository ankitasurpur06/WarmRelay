import json, os, uuid, time, base64, secrets, boto3
from botocore.exceptions import ClientError

table = boto3.resource("dynamodb").Table("Needs")
CLAIM_SECONDS = int(os.environ.get("CLAIM_MINUTES", "60")) * 60
TOPIC = os.environ.get("TOPIC_ARN")  # optional SNS email alerts

def reply(code, body):
    return {"statusCode": code, "headers": {"Content-Type": "application/json"},
            "body": json.dumps(body, default=int)}

def text(data, key):
    value = str(data.get(key, "")).strip()[:80]
    if not value:
        raise ValueError(f"{key} is required")
    return value

def number(data, key, low, high):
    value = int(data.get(key, 0))
    if not low <= value <= high:
        raise ValueError(f"{key} must be {low} to {high}")
    return value

def update(need_id, expression, condition, values):
    table.update_item(Key={"id": need_id}, UpdateExpression=expression,
        ConditionExpression=condition, ExpressionAttributeNames={"#s": "status"},
        ExpressionAttributeValues=values)

def all_needs():
    """Read every need and reopen claims that ran out of time."""
    page = table.scan()
    items = page["Items"]
    while "LastEvaluatedKey" in page:
        page = table.scan(ExclusiveStartKey=page["LastEvaluatedKey"])
        items += page["Items"]
    now = int(time.time())
    for n in items:
        if n["status"] == "CLAIMED" and n.get("claim_until", 0) < now:
            try:
                update(n["id"], "SET #s = :open, tries = :zero REMOVE volunteer, claim_until",
                    "#s = :claimed AND claim_until = :until",
                    {":open": "OPEN", ":claimed": "CLAIMED", ":zero": 0,
                     ":until": n.get("claim_until")})
            except ClientError as e:
                if e.response["Error"]["Code"] != "ConditionalCheckFailedException":
                    raise
                continue
            n["status"] = "OPEN"
            n.pop("volunteer", None)
            if TOPIC:
                boto3.client("sns").publish(TopicArn=TOPIC, Subject="WarmRelay pickup reopened",
                    Message=f"{n['quantity']} {n['item']} for {n['shelter']} needs a new volunteer.")
    return items

def lambda_handler(event, context):
    if "requestContext" not in event:  # scheduled run from EventBridge
        all_needs()
        return {"ok": True}
    method = event["requestContext"]["http"]["method"]
    if method == "GET":
        items = all_needs()
        for n in items:
            n.pop("code", None)  # never send delivery codes to the public
        return reply(200, items)
    if method != "POST":
        return reply(405, {"error": "Method not allowed"})
    try:
        body = event.get("body") or "{}"
        if event.get("isBase64Encoded"):
            body = base64.b64decode(body).decode()
        data = json.loads(body)
        action, now = data.get("action"), int(time.time())
        if action == "add":
            item = {"id": str(uuid.uuid4()), "shelter": text(data, "shelter"),
                    "area": text(data, "area"),
                    "kind": "OFFER" if data.get("kind") == "OFFER" else "NEED", "item": text(data, "item"),
                    "quantity": number(data, "quantity", 1, 1000), "status": "OPEN",
                    "created": now, "needed_by": now + number(data, "hours", 1, 72) * 3600,
                    "code": f"{secrets.randbelow(10000):04d}", "tries": 0}
            table.put_item(Item=item)
            return reply(201, {"code": item["code"]})
        need_id, who = text(data, "id"), text(data, "volunteer")
        if action == "claim":
            update(need_id, "SET #s = :new, volunteer = :v, claim_until = :u",
                "#s = :old", {":new": "CLAIMED", ":old": "OPEN", ":v": who,
                              ":u": now + CLAIM_SECONDS})
        elif action == "deliver":
            mine = "#s = :old AND volunteer = :v AND claim_until >= :now"
            values = {":old": "CLAIMED", ":v": who, ":now": now}
            try:
                update(need_id, "SET #s = :new", mine + " AND tries < :max AND code = :c",
                    {**values, ":new": "DELIVERED", ":max": 5, ":c": text(data, "code")})
            except ClientError as e:
                if e.response["Error"]["Code"] != "ConditionalCheckFailedException":
                    raise
                update(need_id, "SET tries = tries + :one", mine, {**values, ":one": 1})
                return reply(409, {"error": "Wrong code, or too many tries."})
        else:
            raise ValueError("unknown action")
        return reply(200, {"ok": True})
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            return reply(409, {"error": "This pickup changed. Check the list and try again."})
        raise
    except (ValueError, TypeError, AttributeError) as e:
        return reply(400, {"error": str(e)})

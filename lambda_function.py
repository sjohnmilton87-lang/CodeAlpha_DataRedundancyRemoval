"""AWS Lambda entry point, backed by DynamoDB."""
import json
import boto3
from core import process

TABLE = "records"
table = boto3.resource("dynamodb").Table(TABLE)

class DynamoStore:
    def exists(self, k):
        return "Item" in table.get_item(Key={"pk": k}, ConsistentRead=True)

    def names(self):
        # Scan is fine for a demo, but slow and costly for large tables
        args = {"FilterExpression": "begins_with(pk, :p)",
                "ExpressionAttributeValues": {":p": "EMAIL#"}}
        while True:
            page = table.scan(**args)
            for item in page["Items"]:
                yield item["name"]
            if "LastEvaluatedKey" not in page:
                return
            args["ExclusiveStartKey"] = page["LastEvaluatedKey"]

    def add(self, record, keys):
        # All-or-nothing write: blocks duplicates even if two requests race
        client = table.meta.client
        try:
            client.transact_write_items(TransactItems=[
                {"Put": {"TableName": TABLE, "Item": {"pk": k, **record},
                         "ConditionExpression": "attribute_not_exists(pk)"}}
                for k in keys])
            return True
        except client.exceptions.TransactionCanceledException as e:
            reasons = e.response.get("CancellationReasons", [])
            if any(r.get("Code") == "ConditionalCheckFailed" for r in reasons):
                return False
            raise

def lambda_handler(event, context):
    try:
        data = json.loads(event.get("body") or "")
    except json.JSONDecodeError:
        data = None
    result = process(data, DynamoStore())
    code = {"unique": 201, "redundant": 409, "review": 202, "invalid": 400}[result["status"]]
    return {"statusCode": code, "headers": {"Content-Type": "application/json"},
            "body": json.dumps(result)}

# Data Redundancy Removal System (CodeAlpha Task 1)

Each record is classified as **unique**, **redundant**, **invalid** or **review** (possible false positive).
Only unique or confirmed records are stored.

## Run locally
    python -m unittest -v

## Deploy on AWS
1. DynamoDB: create table `records`, partition key `pk` (String).
2. Lambda: create a Python function, upload `core.py` and `lambda_function.py`, click Deploy.
3. IAM: give the function's role `GetItem`, `PutItem` and `Scan` on the `records` table only.
4. API Gateway: create an HTTP API with route `POST /records` pointing to the function.
5. Test:

       curl -X POST YOUR_API_URL/records -H "Content-Type: application/json" \
         -d '{"name":"Asha Kumar","email":"asha@example.com","phone":"9876543210"}'

## Limitations
- The API has no login. Use made-up data, set throttling, and delete the API after your demo.
- The similar-name check scans the whole table, and two simultaneous requests could both pass it.

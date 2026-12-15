#!/usr/bin/env bash
set -euo pipefail

BASE_URL="http://localhost:5000"
USERNAME="useralpha"
PASSWORD="abc12345"

echo "1. Logging in as $USERNAME..."
LOGIN_RESPONSE=$(curl -s -X POST "$BASE_URL/auth/login" \
  -H "Content-Type: application/json" \
  -d "{\"username\": \"$USERNAME\", \"password\": \"$PASSWORD\"}")

TOKEN=$(echo "$LOGIN_RESPONSE" | jq -r '.access_token')
if [ -z "$TOKEN" ] || [ "$TOKEN" = "null" ]; then
  echo "Login failed: $LOGIN_RESPONSE"
  exit 1
fi
echo "   Token acquired: ${TOKEN:0:20}..."

echo "2. Creating item..."
CREATE_RESPONSE=$(curl -s -X POST "$BASE_URL/items" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"name": "Smoke Test Item", "category": "testing", "quantity": 2, "unit": "boxes", "notes": "Automated CRUD check"}')

ITEM_ID=$(echo "$CREATE_RESPONSE" | jq -r '.id // .item.id')
echo "   Created item ID: $ITEM_ID"

echo "3. Reading item $ITEM_ID..."
curl -s -H "Authorization: Bearer $TOKEN" "$BASE_URL/items/$ITEM_ID" | jq .

echo "4. Updating item $ITEM_ID..."
curl -s -X PATCH "$BASE_URL/items/$ITEM_ID" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"quantity": 5, "notes": "Updated via smoke test"}' | jq .

echo "5. Deleting item $ITEM_ID..."
curl -s -i -X DELETE "$BASE_URL/items/$ITEM_ID" \
  -H "Authorization: Bearer $TOKEN" | head -n 1

echo "6. Verifying item $ITEM_ID returns 404..."
STATUS_CODE=$(curl -s -o /dev/null -w "%{http_code}" \
  -H "Authorization: Bearer $TOKEN" "$BASE_URL/items/$ITEM_ID")
echo "   Follow-up GET status: $STATUS_CODE"

if [ "$STATUS_CODE" != "404" ]; then
  echo "Expected 404 after delete, got $STATUS_CODE"
  exit 1
fi

echo "All CRUD smoke checks passed!"

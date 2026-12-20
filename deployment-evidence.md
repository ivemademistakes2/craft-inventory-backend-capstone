# Deployment Evidence

## 1. Host + URL

Host: Render
Service name: craft-inventory-backend-capstone
Live URL: https://craft-inventory-backend-capstone.onrender.com

## 2. Health check: local vs live

### Local (Docker):


**Command:**

```bash
curl -i http://localhost:8000/health
```

**Response (trimmed):**


HTTP/1.1 200 OK
Content-Type: application/json
{"status":"ok"}


### Live (Render):


**Command:**

```bash
curl -i https://craft-inventory-backend-capstone.onrender.com/health
```

**Response:**


HTTP/2 200
content-type: application/json
x-render-origin-server: gunicorn
{"status":"ok"}


This shows the deployed app responds to `/health` with the same 200 + JSON as the local Docker version.

---

## 3. Live auth + items flow


Using the live URL:


BASE_URL="https://craft-inventory-backend-capstone.onrender.com"


### LOGIN

**Command:**

```bash
curl -sS -X POST "$BASE_URL/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"render-test@example.com","password":"Password123!"}'
```

**Response (trimmed):**


HTTP/2 200
content-type: application/json
{
"access_token": "eyJhbGciOiJIUzI1NiIsInR5c..." (JWT shortened)
}


### CREATE ITEM

**Command:**

```bash
curl -sS -i -X POST "$BASE_URL/items"
-H "Authorization: Bearer <JWT_FROM_LOGIN>"
-H "Content-Type: application/json"
-d '{"name":"Yarn Skein (Render)","quantity":3}'
```

**Response:**


HTTP/2 201
content-type: application/json

{
"id": 1,
"name": "Yarn Skein (Render)",
"quantity": 3,
"user_id": 1,
"category": null,
"notes": null,
"unit": null,
"created_at": "2026-12-20T04:43:14.158368",
"updated_at": "2026-12-20T04:43:14.158370"
}


### LIST ITEMS

**Command:**

```bash
curl -sS "$BASE_URL/items?page=1&per_page=20"
-H "Authorization: Bearer <JWT_FROM_LOGIN>"
```


**Response:**


{
  "items": [
    {
      "id": 1,
      "name": "Yarn Skein (Render)",
      "quantity": 3,
      "user_id": 1,
      "category": null,
      "notes": null,
      "unit": null,
      "created_at": "2026-12-20T04:43:14.158368",
      "updated_at": "2026-12-20T04:43:14.158370"
    }
  ],
  "page": 1,
  "pages": 1,
  "per_page": 20,
  "total": 1
}


This shows that on the live host:


`POST /auth/login` returns a JWT.
`POST /items` creates an item with 201 and the expected JSON shape.
`GET /items` returns the pagination envelope and only the current user’s items.

---


## 4. Config summary (host vs local)
Production host: Render Web Service (Docker)

Production database: Neon Postgres via `DATABASE_URL` env var

Secrets (JWT secret, DB URL) are set as Render environment variables, not committed to git.

App is started on Render with:

```bash
gunicorn -b 0.0.0.0:$PORT app:create_app()
```

Health check path on Render: `/health`
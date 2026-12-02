# API Plan – Craft Inventory Backend

## Core Resource

- **Resource name (plural in URLs):** `inventory-items`
- **Ownership:** Each inventory item belongs to a single crafter (user-owned).

---

## Endpoint Contract Table

| Method | Path                      | Purpose                                      | Access Level    | Success Status | Possible Errors                |
|--------|---------------------------|----------------------------------------------|-----------------|----------------|--------------------------------|
| GET    | /inventory-items          | List all inventory items for the user        | Logged-in only | 200 OK         | 401 Unauthorized             |
| POST   | /inventory-items          | Create a new inventory item                  | Logged-in only | 201 Created    | 400 Bad Request, 401 Unauthorized  |
| GET    | /inventory-items/{id}     | Get a specific inventory item by id          | Logged-in only | 200 OK         | 401 Unauthorized, 403 Forbidden, 404 Not Found     |
| PUT    | /inventory-items/{id}     | Update an existing inventory item            | Logged-in only | 200 OK | 400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found        |
| DELETE | /inventory-items/{id}     | Delete an existing inventory item            | Logged-in only | 204 No Content | 401 Unauthorized, 403 Forbidden, 404 Not Found              |

> Replace the `?` with your real decisions.

---

## Auth/User Endpoints

| Method | Path        | Purpose                      | Access Level | Success Status | Possible Errors                |
|--------|-------------|------------------------------|--------------|----------------|--------------------------------|
| POST   | /register   | Create a new user account    | Public       | 201 Created    | 400 Bad Request               |
| POST   | /login      | Log in user                  | Public       | 200 OK         | 400 Bad Request, 401 Unauthorized |
| GET    | /profile    | Get current user profile     | Logged-in    | 200 OK         | 401 Unauthorized              |
| PUT    | /profile    | Update current user profile  | Logged-in    | 200 OK         | 400 Bad Request, 401 Unauthorized        |
# Auth audit

## Stored password_hash check
>>> user = User.query.first()
>>> print(user.username)
foxgamma1
>>> print(user.password_hash)
scrypt:32768:8:1$cyUDMO4bt0CBBQPG$2b8e4fb9f557d8240ebd1ce8167f936975b705375c0decb7112e7c3dbb936ca430b59a99ebc8a5552968651995bcf1928f114a880445b6abbe9788abaf66abdf

passwords are stored as salted cryptographic hashes rather than plaintext



## Correct password login

curl -X POST http://127.0.0.1:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "useromega", "password": "--REDACTED--"}'      

{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI0Iiwicm9sZSI6InVzZXIiLCJpYXQiOjE3OTY4MDg3MTMsImV4cCI6MTc5NjgxMjMxM30._4PxeqqusdlyyBcLdTX491Kgn6lvZ2DGxwP0bTvGA0M",
  "expires_in": 3600,
  "token_type": "Bearer"
}

valid credentials verify against the stored hash and return a signed JWT



## Wrong password login
curl -X POST http://127.0.0.1:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "useromega", "password": "wrongpassword1"}'

{
  "code": "INVALID_CREDENTIALS",
  "message": "Invalid username or password"
}

server returns HTTP 401 with INVALID_CREDENTIALS and no token

incorrect passwords are rejected cleanly with 401 INVALID_CREDENTIALS without leaking whether the username exists

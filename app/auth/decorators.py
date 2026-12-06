from functools import wraps
import jwt
from flask import current_app, g, jsonify, request

def unauthorized(message: str = "Missing or invalid authorization token"):
    return jsonify({
      "code": "UNAUTHORIZED",
      "message": message  
    }), 401

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")

        if not auth_header.startswith("Bearer "):
            return unauthorized("Authorization header must start with Bearer")

        token = auth_header.removeprefix("Bearer ").strip()
        if not token:
            return unauthorized("Bearer token is missing")

        secret = current_app.config.get("JWT_SECRET")
        if not secret: 
            return jsonify({
                "code": "SERVER_MISCONFIGURED",
                "message": "JWT_SECRET is not configured"
            }), 500

        try:
            payload = jwt.decode(token, secret, algorithms=["HS256"])
            sub = payload.get("sub")
            if sub is None:
                return unauthorized("Token subject is missing")

            g.current_user_id = int(sub)
            g.current_user_role = payload.get("role")
        except jwt.ExpiredSignatureError:
            return unauthorized("Token has expired")
        except (jwt.InvalidTokenError, ValueError, TypeError):
            return unauthorized("Invalid authorization token")

        return fn(*args, **kwargs)

    return wrapper
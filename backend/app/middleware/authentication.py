from fastapi import Depends, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from starlette.requests import Request
from database.models import User, Role
from app.services.auth import get_current_user
from sqlmodel import Session, select
from database.models.connections import engine
from app.constants import PUBLIC_PATHS
import os
import jwt
from dotenv import load_dotenv

load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")




class JWTAuthenticationMiddleware(BaseHTTPMiddleware):
  
    async def dispatch(self, request: Request, call_next):
        # Get the path
        path = request.url.path
        
        # Debug: Print path for troubleshooting
        print(f"🔍 Middleware checking path: {path}")
        print(f"🔍 Method: {request.method}")
        
        # Check if it's a webhook endpoint - allow any path containing "/webhook"
        is_webhook = "/webhook" in path
        
        # Allow public paths (no JWT required)
        # Check exact match or if path starts with any public path
        is_public = (
            path in PUBLIC_PATHS or 
            any(path.startswith(public_path.rstrip("/")) for public_path in PUBLIC_PATHS) or
            is_webhook  # Explicitly allow ALL webhook endpoints
        )
        
        if is_public:
            print(f"✅ Path {path} is public, skipping authentication")
            return await call_next(request)
        
        print(f"🔒 Path {path} requires authentication")

        # Read Authorization header
        auth_header = request.headers.get("Authorization")

        if not auth_header or not auth_header.startswith("Bearer "):
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": "Missing Authorization Header"},
                headers={"WWW-Authenticate": "Bearer"}
            )

        token = auth_header.split(" ")[1]

        try:
            # Decode the token
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

            # Extract user email and name
            id = payload.get("id")
            
            
            if id is None:
                return JSONResponse(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    content={"detail": "Invalid token payload"}
                )

            # Fetch user from DB using SQLModel
            with Session(engine) as session:
                statement = select(User).where(User.id == id)
                user = session.exec(statement).first()

                if not user:
                    return JSONResponse(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        content={"detail": "User not found"}
                    )

            # Attach user to request state
            request.state.user = user

        except jwt.ExpiredSignatureError:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": "Token expired"},
                headers={"WWW-Authenticate": "Bearer"}
            )

        except jwt.InvalidTokenError:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": "Invalid token"},
                headers={"WWW-Authenticate": "Bearer"}
            )
        except Exception as e:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": f"Authentication failed: {str(e)}"}
            )

        return await call_next(request)



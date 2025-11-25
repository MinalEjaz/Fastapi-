from fastapi import Depends, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from starlette.requests import Request
from database.models import User, Role
from app.services.auth import get_current_user
from sqlmodel import Session, select
from database.models.connections import engine
import os
import jwt
from dotenv import load_dotenv

load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")

PUBLIC_PATHS = [
    "/api/users/login",
    "/api/users/",
    "/api/users/me",  # Allow /me endpoint for all authenticated users
    "/docs",
    "/api/openapi.json"
]

# Admin-only endpoints (require admin role)
ADMIN_PATHS = [
    "/api/users/UsersList",
    "/api/users/users",
    "/api/users/"  # Delete endpoint pattern
]
def get_admin_user(current_user: User = Depends(get_current_user)) -> User:
   
    if current_user.role != Role.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin users can access this endpoint"
        )
    return current_user

class JWTAuthenticationMiddleware(BaseHTTPMiddleware):
  
    async def dispatch(self, request: Request, call_next):
        # Get the path
        path = request.url.path
        
        # Allow public paths (no JWT required)
        if path in PUBLIC_PATHS:
            return await call_next(request)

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
            email = payload.get("sub")
            name = payload.get("name")
            
            if email is None:
                return JSONResponse(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    content={"detail": "Invalid token payload"}
                )

            # Fetch user from DB using SQLModel
            with Session(engine) as session:
                statement = select(User).where((User.email == email) & (User.name == name))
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


class AdminCheckMiddleware(BaseHTTPMiddleware):
    
    async def dispatch(self, request: Request, call_next):
        # Get the path
        path = request.url.path
        
        # Allow public paths (no admin check needed)
        if path in PUBLIC_PATHS:
            return await call_next(request)
        
        # Check if endpoint requires admin
        # Admin endpoints: UsersList, users (list), and delete endpoints
        is_admin_endpoint = (
            path in ["/api/users/UsersList", "/api/users/users"] or
            (path.startswith("/api/users/") and path not in PUBLIC_PATHS and path != "/api/users/me")
        )
        
        # If not an admin endpoint, skip admin check
        if not is_admin_endpoint:
            return await call_next(request)
        
        # Get user from request state (set by JWT middleware)
        user = getattr(request.state, 'user', None)
        
        if not user:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": "User not authenticated"}
            )
        
        # Check if user is admin
        if user.role != Role.ADMIN:
            return JSONResponse(
                status_code=status.HTTP_403_FORBIDDEN,
                content={"detail": "Only admin users can access this endpoint"}
            )
        
        return await call_next(request)
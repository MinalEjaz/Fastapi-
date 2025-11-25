from passlib.context import CryptContext
from typing import Annotated, Optional
from fastapi import Depends,HTTPException,status, Query
from sqlmodel import Session, select
from datetime import datetime, timedelta, timezone
from fastapi.security import OAuth2PasswordBearer
from database.models import User, Role
from database.models.connections import get_session
from pydantic import BaseModel, EmailStr
import jwt
import os
from dotenv import load_dotenv



pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/users/login")


#load environment variables
load_dotenv()
SECRET_KEY=os.getenv("SECRET_KEY")
ALGORITHM=os.getenv("ALGORITHM")
# function to hash password
def hash_password(password: str) -> str:
    return pwd_context.hash(password)

#verification
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

#authentication
def authenticate(session:Session, email:str, password:str):
    statement = select(User).where(User.email == email)
    user = session.exec(statement).first()
    if not user:
        return False
    if not verify_password(password, user.password_hash):
        return False
    return user

    
def create_access_token(data: dict, expires_delta: timedelta|None=None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc)+ expires_delta
    else:
        expire = datetime.now(timezone.utc)+ timedelta(minutes=15)
    
    to_encode.update({"exp": expire})
    encode_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM) 
    return encode_jwt       

# Get current user from token
def get_current_user(
    token: str = Depends(oauth2_scheme),
    session: Session = Depends(get_session)
) -> User:
    
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Decode and verify token
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        name: str = payload.get("name")
        if email is None or name is None:
            raise credentials_exception
        
        
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError:
        raise credentials_exception
    
    # Get user from database
    statement = select(User).where((User.email == email) & (User.name == name)
)
    user = session.exec(statement).first()
    if user is None:
        raise credentials_exception
    
    return user


# User Response Model
class userResponse(BaseModel):
    id: str
    full_name: str
    email: EmailStr
    role: Role


# Get all users list
def get_users_list(session: Session):
    statement = select(User)
    users = session.exec(statement).all()
    return [userResponse(
        id=user.id,
        full_name=user.name,
        email=user.email,
        role=user.role
    ) for user in users]


# Get users list with pagination, search, and filtering
def list_users(
    session: Session,
    page: int = 1,
    limit: int = 10,
    search: Optional[str] = None,
    role: Optional[str] = None,
):
    statement = select(User)

    # Filter by role
    if role:
        statement = statement.where(User.role == role)

    # Search in name OR email
    if search:
        search_text = f"%{search}%"
        statement = statement.where(
            (User.name.ilike(search_text)) |
            (User.email.ilike(search_text))
        )

    # Pagination
    offset = (page - 1) * limit
    statement = statement.offset(offset).limit(limit)

    users = session.exec(statement).all()
    return [userResponse(
        id=user.id,
        full_name=user.name,
        email=user.email,
        role=user.role
    ) for user in users]



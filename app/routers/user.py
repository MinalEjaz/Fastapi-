from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel, ConfigDict, Field, EmailStr,AliasChoices
from database.models import User,Role
import os
from dotenv import load_dotenv
from fastapi.security import OAuth2PasswordRequestForm
from typing import Annotated
from datetime import timedelta
from sqlmodel import Session,select
from database.models.connections import get_session
from app.services.auth import authenticate, create_access_token, hash_password, verify_password, get_current_user
load_dotenv()
ACCESS_TOKEN_EXPIRE_MINUTES=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))

class createUser(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    name: str=Field(validation_alias=AliasChoices("full_name","username","name"))
    email:EmailStr
    password:str
    confirm_password:str=Field(validation_alias=AliasChoices("confirmPassword","Confirm_password"))
    
class userResponse(BaseModel):
    id:str
    full_name:str
    email:EmailStr
    role:Role
    
class Token(BaseModel):
    access_token: str
    token_type: str
    
router = APIRouter(prefix="/users", tags=["users"])

@router.post("/")
def create_user(user_data: createUser, session: Session = Depends(get_session)):
    # check if passwords match
    if user_data.password != user_data.confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match")

    # check if email already exists
    statement = select(User).where(User.email == user_data.email)
    existing_user = session.exec(statement).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already exists")

    # hash password before saving
    hashed_password = hash_password(user_data.password)
    
    new_user = User(
        name=user_data.name,
        email=user_data.email,
        password_hash=hashed_password
    )
    
    session.add(new_user)
    session.commit()
    session.refresh(new_user)
    
    payload=userResponse(
        id= new_user.id,
        full_name=new_user.name,
        email= new_user.email,
        role=new_user.role
    )
    
    return {"message":"User created successfully","user":payload}

@router.post("/login")
async def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    session: Session = Depends(get_session)
) -> Token:
    # Use form_data.username and form_data.password
    user = authenticate(session, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return Token(access_token=access_token, token_type="bearer")

@router.get("/me")
def get_current_user_info(current_user: User = Depends(get_current_user)):
    """
    Get current authenticated user's information.
    This is a protected route - requires valid JWT token.
    """
    return userResponse(
        id=current_user.id,
        full_name=current_user.name,
        email=current_user.email,
        role=current_user.role
    )
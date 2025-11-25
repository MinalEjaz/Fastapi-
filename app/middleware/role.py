from fastapi import Depends, HTTPException, status
from database.models import User, Role
from app.services.auth import get_current_user
from typing import List


def CheckRole(allowed_roles: List[Role]):
   
    def role_checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Operation not permitted for your role"
            )
        return user
    
    return role_checker


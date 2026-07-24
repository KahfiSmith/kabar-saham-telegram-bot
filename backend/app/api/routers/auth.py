from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from app.core.config import settings
from app.core.security import create_access_token

router = APIRouter()

@router.post("/login")
def login_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    if form_data.username != "admin" or form_data.password != settings.admin_password:
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    
    access_token = create_access_token(subject="admin")
    return {
        "access_token": access_token,
        "token_type": "bearer",
    }


import os
from datetime import datetime, timedelta, timezone

import jwt

from pwdlib import PasswordHash

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from .database import (
    get_connection,
    get_user_by_email,
    get_user_by_id,
    create_user,
    add_to_watchlist,
    remove_from_watchlist,
    get_watchlist
)


router = APIRouter(prefix="/api/auth", tags=["Authentication"])

password_hash = PasswordHash.recommended()
security = HTTPBearer()

SECRET_KEY = os.getenv(
    "SECRET_KEY",
    "development-secret-change-this-before-deployment"
)

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24


# ==========================================
# REQUEST MODELS
# ==========================================

class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: str
    password: str


class WatchlistRequest(BaseModel):
    movie_id: int = Field(gt=0)


# ==========================================
# TOKEN CREATION
# ==========================================

def create_access_token(user_id):

    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "exp": expires_at
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


# ==========================================
# CURRENT USER
# ==========================================

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):

    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = int(payload.get("sub"))

    except (jwt.InvalidTokenError, TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired login token.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user = get_user_by_id(user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account not found."
        )

    return dict(user)


# ==========================================
# REGISTER
# ==========================================

@router.post("/register", status_code=201)
def register_user(data: RegisterRequest):

    name = data.name.strip()
    email = data.email.strip().lower()

    if not name:
        raise HTTPException(
            status_code=400,
            detail="Name cannot be empty."
        )

    if "@" not in email or "." not in email.split("@")[-1]:
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid email address."
        )

    if get_user_by_email(email):
        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists."
        )

    hashed_password = password_hash.hash(data.password)

    try:
        user_id = create_user(
            name,
            email,
            hashed_password
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to create your account."
        )

    return {
        "message": "Account created successfully.",
        "user": {
            "id": user_id,
            "name": name,
            "email": email
        }
    }


# ==========================================
# LOGIN
# ==========================================

@router.post("/login")
def login_user(data: LoginRequest):

    email = data.email.strip().lower()

    user = get_user_by_email(email)

    if not user or not password_hash.verify(
        data.password,
        user["password_hash"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password."
        )

    token = create_access_token(user["id"])

    return {
        "message": "Login successful.",
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"]
        }
    }


# ==========================================
# GET LOGGED-IN USER
# ==========================================

@router.get("/me")
def get_profile(
    current_user: dict = Depends(get_current_user)
):

    return {
        "user": current_user
    }


# ==========================================
# GET PERSONAL WATCHLIST
# ==========================================

@router.get("/watchlist")
def view_watchlist(
    current_user: dict = Depends(get_current_user)
):

    items = get_watchlist(current_user["id"])

    return {
        "count": len(items),
        "watchlist": [
            dict(item) for item in items
        ]
    }


# ==========================================
# ADD MOVIE TO WATCHLIST
# ==========================================

@router.post("/watchlist")
def save_movie(
    data: WatchlistRequest,
    current_user: dict = Depends(get_current_user)
):

    add_to_watchlist(
        current_user["id"],
        data.movie_id
    )

    return {
        "message": "Movie added to your watchlist.",
        "movie_id": data.movie_id
    }


# ==========================================
# REMOVE MOVIE FROM WATCHLIST
# ==========================================

@router.delete("/watchlist/{movie_id}")
def delete_movie(
    movie_id: int,
    current_user: dict = Depends(get_current_user)
):

    remove_from_watchlist(
        current_user["id"],
        movie_id
    )

    return {
        "message": "Movie removed from your watchlist.",
        "movie_id": movie_id
    }

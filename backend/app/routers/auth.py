from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token
from app.db.session import get_db
from app.dependencies import get_current_token, get_current_user
from app.models.retailer_detail import RetailerDetail
from app.schemas.auth import (
    AuthResponse,
    ChangePasswordRequest,
    LoginRequest,
    MessageResponse,
    RegisterRequest,
    RetailerResponse,
)
from app.services.auth_service import (
    authenticate_retailer,
    block_token,
    change_password,
    register_retailer,
)


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register(
    payload: RegisterRequest,
    db: Annotated[Session, Depends(get_db)],
) -> AuthResponse:
    retailer = register_retailer(db, payload)
    access_token = create_access_token(
        subject=retailer.email_address,
        retailer_id=retailer.id,
        email_address=retailer.email_address,
        status=retailer.status,
        verification_status=retailer.verification_status,
    )
    return AuthResponse(access_token=access_token, retailer=RetailerResponse.model_validate(retailer))


@router.post("/login", response_model=AuthResponse)
def login(
    payload: LoginRequest,
    db: Annotated[Session, Depends(get_db)],
) -> AuthResponse:
    retailer = authenticate_retailer(db, payload)
    access_token = create_access_token(
        subject=retailer.email_address,
        retailer_id=retailer.id,
        email_address=retailer.email_address,
        status=retailer.status,
        verification_status=retailer.verification_status,
    )
    return AuthResponse(access_token=access_token, retailer=RetailerResponse.model_validate(retailer))


@router.get("/profile", response_model=RetailerResponse)
def profile(
    current_user: Annotated[RetailerDetail, Depends(get_current_user)],
) -> RetailerResponse:
    return RetailerResponse.model_validate(current_user)


@router.put("/change-password", response_model=MessageResponse)
def update_password(
    payload: ChangePasswordRequest,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[RetailerDetail, Depends(get_current_user)],
) -> MessageResponse:
    change_password(db, current_user, payload)
    return MessageResponse(message="Password changed successfully")


@router.post("/logout", response_model=MessageResponse)
def logout(
    db: Annotated[Session, Depends(get_db)],
    token: Annotated[str, Depends(get_current_token)],
) -> MessageResponse:
    block_token(db, token)
    return MessageResponse(message="Logged out successfully")

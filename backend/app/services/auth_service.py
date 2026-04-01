from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.core.security import get_password_hash, verify_password
from app.models.retailer_detail import RetailerDetail
from app.models.token_blocklist import TokenBlocklist
from app.schemas.auth import ChangePasswordRequest, LoginRequest, RegisterRequest


def ensure_supporting_tables(db: Session) -> None:
    db.execute(
        text(
            """
            CREATE TABLE IF NOT EXISTS token_blocklist (
                id SERIAL PRIMARY KEY,
                token VARCHAR(1024) UNIQUE NOT NULL,
                blocked_on TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL
            )
            """
        )
    )
    db.commit()


def get_retailer_by_email(db: Session, email_address: str) -> RetailerDetail | None:
    query = select(RetailerDetail).where(RetailerDetail.email_address == email_address.lower())
    return db.scalar(query)


def get_retailer_by_id(db: Session, retailer_id: int) -> RetailerDetail | None:
    query = select(RetailerDetail).where(RetailerDetail.id == retailer_id)
    return db.scalar(query)


def register_retailer(db: Session, payload: RegisterRequest) -> RetailerDetail:
    if get_retailer_by_email(db, payload.email_address):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email address already registered")

    if payload.tax_id:
        tax_exists = db.scalar(select(RetailerDetail).where(RetailerDetail.tax_id == payload.tax_id.strip()))
        if tax_exists is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Tax ID already registered")

    retailer = RetailerDetail(
        first_name=payload.first_name.strip(),
        last_name=payload.last_name.strip(),
        business_name=payload.business_name.strip(),
        email_address=payload.email_address.lower(),
        phone_number=payload.phone_number.strip() if payload.phone_number else None,
        password_hash=get_password_hash(payload.password),
        business_type=payload.business_type.strip() if payload.business_type else None,
        number_of_locations=payload.number_of_locations,
        street_address=payload.street_address.strip() if payload.street_address else None,
        city=payload.city.strip() if payload.city else None,
        state=payload.state.strip() if payload.state else None,
        zip_code=payload.zip_code.strip() if payload.zip_code else None,
        country=payload.country.strip() if payload.country else None,
        tax_id=payload.tax_id.strip() if payload.tax_id else None,
        website=payload.website.strip() if payload.website else None,
        subscription_plan=payload.subscription_plan.strip() if payload.subscription_plan else None,
        status="pending",
        is_verified=False,
        verification_status="pending",
        is_active=True,
    )
    db.add(retailer)
    db.commit()
    db.refresh(retailer)
    return retailer


def authenticate_retailer(db: Session, payload: LoginRequest) -> RetailerDetail:
    retailer = get_retailer_by_email(db, payload.email_address)
    if not retailer or not verify_password(payload.password, retailer.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email address or password",
        )
    if not retailer.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Retailer account is inactive")
    if retailer.status != "approved" or not retailer.is_verified or retailer.verification_status != "verified":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Retailer account is not verified yet",
        )

    retailer.last_login_at = datetime.utcnow()
    retailer.updated_at = datetime.utcnow()
    db.add(retailer)
    db.commit()
    db.refresh(retailer)
    return retailer


def change_password(db: Session, retailer: RetailerDetail, payload: ChangePasswordRequest) -> RetailerDetail:
    if not verify_password(payload.current_password, retailer.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect",
        )
    if payload.current_password == payload.new_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be different from current password",
        )

    retailer.password_hash = get_password_hash(payload.new_password)
    retailer.updated_at = datetime.utcnow()
    db.add(retailer)
    db.commit()
    db.refresh(retailer)
    return retailer


def block_token(db: Session, token: str) -> None:
    exists = db.scalar(select(TokenBlocklist).where(TokenBlocklist.token == token))
    if exists is None:
        db.add(TokenBlocklist(token=token))
        db.commit()


def is_token_blocked(db: Session, token: str) -> bool:
    query = select(TokenBlocklist.id).where(TokenBlocklist.token == token)
    return db.scalar(query) is not None

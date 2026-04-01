from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    business_name: str = Field(..., min_length=1, max_length=255)
    email_address: EmailStr
    phone_number: str | None = Field(default=None, max_length=20)
    password: str = Field(..., min_length=8, max_length=128)
    business_type: str | None = Field(default=None, max_length=100)
    number_of_locations: int = Field(default=1, ge=0)
    street_address: str | None = None
    city: str | None = Field(default=None, max_length=100)
    state: str | None = Field(default=None, max_length=100)
    zip_code: str | None = Field(default=None, max_length=20)
    country: str | None = Field(default=None, max_length=100)
    tax_id: str | None = Field(default=None, max_length=50)
    website: str | None = Field(default=None, max_length=255)
    subscription_plan: str | None = Field(default=None, max_length=100)


class LoginRequest(BaseModel):
    email_address: EmailStr
    password: str = Field(..., min_length=8, max_length=128)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(..., min_length=8, max_length=128)
    new_password: str = Field(..., min_length=8, max_length=128)

    @field_validator("new_password")
    @classmethod
    def validate_new_password(cls, value: str) -> str:
        return value.strip()


class RetailerResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    business_name: str
    email_address: EmailStr
    phone_number: str | None
    business_type: str | None
    number_of_locations: int
    street_address: str | None
    city: str | None
    state: str | None
    zip_code: str | None
    country: str | None
    tax_id: str | None
    website: str | None
    subscription_plan: str | None
    status: str
    is_verified: bool
    verification_status: str
    verified_at: datetime | None
    verified_by_admin_id: int | None
    verified_by: str | None
    is_active: bool
    last_login_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    retailer: RetailerResponse


class MessageResponse(BaseModel):
    message: str

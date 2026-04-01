# Retailer Auth Backend

FastAPI backend for retailer authentication APIs using PostgreSQL.

## APIs

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `GET /api/v1/auth/profile`
- `PUT /api/v1/auth/change-password`
- `POST /api/v1/auth/logout`

## Flow

1. Retailer registers in `retailer_details`.
2. Retailer stays in `pending` verification state.
3. Only `approved` and `verified` retailers can log in.
4. After verification, you can create `retailer_users` for admin/staff under that retailer.

## Setup

1. Create a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create `.env` from `.env.example` and add your PostgreSQL connection string. Note: your live Azure database is `retailer` in lowercase.
4. Run the server:

```bash
uvicorn app.main:app --reload
```

## Notes

- Registration creates retailers in `retailer_details`.
- Passwords are stored in `password_hash` using Argon2.
- Login is allowed only when `status = approved`, `is_verified = true`, and `verification_status = verified`.
- Logout revokes the current bearer token by storing it in `token_blocklist`.
- `retailer_users` should be created only after retailer verification.
- `httpx` is included for local API verification with FastAPI TestClient.

## Quick test flow

Open Swagger after starting the server:

- `http://127.0.0.1:8000/docs`

### Register retailer

```json
{
  "first_name": "Ravi",
  "last_name": "Kumar",
  "business_name": "Ravi Retail Mart",
  "email_address": "ravi.new@example.com",
  "phone_number": "9876543210",
  "password": "StrongPass123",
  "business_type": "Grocery",
  "number_of_locations": 1,
  "street_address": "12 Market Street",
  "city": "Hyderabad",
  "state": "Telangana",
  "zip_code": "500001",
  "country": "India",
  "tax_id": "GSTIN123456",
  "website": "https://raviretail.example.com",
  "subscription_plan": "basic"
}
```

### Login retailer

```json
{
  "email_address": "ravi@test.com",
  "password": "StrongPass123"
}
```

### Change password

```json
{
  "current_password": "StrongPass123",
  "new_password": "NewStrongPass123"
}
```

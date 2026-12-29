from pydantic import BaseModel, Field, EmailStr


class SuperAdminCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=150)

    phone: str = Field(..., min_length=10, max_length=20)

    email: EmailStr

    password: str = Field(..., min_length=8, max_length=72)
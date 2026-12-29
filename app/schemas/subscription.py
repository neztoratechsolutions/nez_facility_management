
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from decimal import Decimal


# --------------------------------------------------
# CREATE SUBSCRIPTION PLAN
# --------------------------------------------------

class SubscriptionPlanCreate(BaseModel):
    plan_name: str = Field(..., min_length=2, max_length=150)
    description: Optional[str] = None
    price: Decimal = Field(..., ge=0)
    duration_days: int = Field(..., gt=0)
    features: Optional[str] = None


# --------------------------------------------------
# UPDATE SUBSCRIPTION PLAN
# All fields are optional for partial updates
# --------------------------------------------------

class SubscriptionPlanUpdate(BaseModel):
    plan_name: Optional[str] = Field(
        default=None, min_length=2, max_length=150
    )
    description: Optional[str] = None
    price: Optional[Decimal] = Field(
        default=None, ge=0
    )
    duration_days: Optional[int] = Field(
        default=None, gt=0
    )
    features: Optional[str] = None
    is_active: Optional[bool] = None


# --------------------------------------------------
# SUBSCRIPTION PLAN RESPONSE
# --------------------------------------------------

class SubscriptionPlanResponse(BaseModel):
    id: int
    plan_name: str
    description: Optional[str] = None
    price: Decimal
    duration_days: int
    features: Optional[str] = None
    is_active: bool

    model_config = ConfigDict(from_attributes=True)

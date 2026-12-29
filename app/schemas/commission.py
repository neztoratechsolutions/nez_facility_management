
from pydantic import BaseModel, Field, ConfigDict
from decimal import Decimal
from typing import Optional, Literal


# --------------------------------------------------
# CREATE COMMISSION
# --------------------------------------------------

class CategoryCommissionCreate(BaseModel):

    category_id: int = Field(..., gt=0)

    rate: Decimal = Field(default=Decimal("0.00"), ge=0)

    percentage: Decimal = Field(
        default=Decimal("0.00"),
        ge=0,
        le=100
    )

    commission_type: Literal["rate", "percentage"] = "percentage"


# --------------------------------------------------
# UPDATE COMMISSION
# Partial update supported
# --------------------------------------------------

class CategoryCommissionUpdate(BaseModel):

    rate: Optional[Decimal] = Field(default=None, ge=0)

    percentage: Optional[Decimal] = Field(
        default=None,
        ge=0,
        le=100
    )

    commission_type: Optional[
        Literal["rate", "percentage"]
    ] = None

    is_active: Optional[bool] = None


# --------------------------------------------------
# COMMISSION RESPONSE
# --------------------------------------------------

class CategoryCommissionResponse(BaseModel):

    id: int
    category_id: int
    rate: Decimal
    percentage: Decimal
    commission_type: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)

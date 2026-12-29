
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.subscription import SubscriptionPlan
from app.models.provider_subscription import ProviderSubscription

from app.schemas.subscription import (
    SubscriptionPlanCreate,
    SubscriptionPlanUpdate,
    SubscriptionPlanResponse
)


from app.dependencies import get_current_user


router = APIRouter(
    prefix="/subscriptions",
    tags=["Subscriptions"]
)
def verify_superadmin(current_user: User):

    if current_user.account_type != "superadmin":
        raise HTTPException(
            status_code=403,
            detail="Only Super Admin can perform this action"
        )

    if not current_user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Your account is inactive"
        )

    return current_user


def verify_service_provider(current_user: User):

    if current_user.account_type != "service_provider":
        raise HTTPException(
            status_code=403,
            detail="Only service providers can perform this action"
        )

    if not current_user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Your account is inactive"
        )

    return current_user

@router.post(
    "/",
    response_model=SubscriptionPlanResponse,
    status_code=201
)
def create_subscription_plan(
    data: SubscriptionPlanCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    verify_superadmin(current_user)

    plan = SubscriptionPlan(
        plan_name=data.plan_name,
        description=data.description,
        price=data.price,
        duration_days=data.duration_days,
        features=data.features,
        is_active=True
    )

    db.add(plan)
    db.commit()
    db.refresh(plan)

    return plan


@router.get("/admin/all")
def get_all_subscription_plans(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    verify_superadmin(current_user)

    plans = db.query(SubscriptionPlan).order_by(
        SubscriptionPlan.id.desc()
    ).all()

    return {
        "total": len(plans),
        "subscriptions": plans
    }
@router.get("/available")
def get_available_subscription_plans(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    verify_service_provider(current_user)

    plans = db.query(SubscriptionPlan).filter(
        SubscriptionPlan.is_active.is_(True)
    ).order_by(
        SubscriptionPlan.price.asc()
    ).all()

    return {
        "total": len(plans),
        "subscriptions": plans
    }

@router.get("/my/history")
def my_subscription_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    verify_service_provider(current_user)

    subscriptions = db.query(
        ProviderSubscription
    ).filter(
        ProviderSubscription.provider_id == current_user.id
    ).order_by(
        ProviderSubscription.id.desc()
    ).all()

    return {
        "total": len(subscriptions),
        "subscriptions": subscriptions
    }

@router.get(
    "/{plan_id}",
    response_model=SubscriptionPlanResponse
)
def get_subscription_plan(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    verify_superadmin(current_user)

    plan = db.query(SubscriptionPlan).filter(
        SubscriptionPlan.id == plan_id
    ).first()

    if not plan:
        raise HTTPException(
            status_code=404,
            detail="Subscription plan not found"
        )

    return plan

@router.put(
    "/{plan_id}",
    response_model=SubscriptionPlanResponse
)
def update_subscription_plan(
    plan_id: int,
    data: SubscriptionPlanUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    verify_superadmin(current_user)

    plan = db.query(SubscriptionPlan).filter(
        SubscriptionPlan.id == plan_id
    ).first()

    if not plan:
        raise HTTPException(
            status_code=404,
            detail="Subscription plan not found"
        )
    update_data = data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="Please provide at least one field to update"
        )
    for field, value in update_data.items():
        setattr(plan, field, value)

    plan.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(plan)

    return plan

@router.delete("/{plan_id}")
def delete_subscription_plan(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    verify_superadmin(current_user)

    plan = db.query(SubscriptionPlan).filter(
        SubscriptionPlan.id == plan_id
    ).first()

    if not plan:
        raise HTTPException(
            status_code=404,
            detail="Subscription plan not found"
        )

    if not plan.is_active:
        raise HTTPException(
            status_code=400,
            detail="Subscription plan is already inactive"
        )

    plan.is_active = False

    db.commit()

    return {
        "message": "Subscription plan deactivated successfully",
        "plan_id": plan_id
    }

@router.post("/purchase/{plan_id}", status_code=201)
def purchase_subscription(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    verify_service_provider(current_user)

    plan = db.query(SubscriptionPlan).filter(
        SubscriptionPlan.id == plan_id,
        SubscriptionPlan.is_active.is_(True)
    ).first()

    if not plan:
        raise HTTPException(
            status_code=404,
            detail="Subscription plan not found or inactive"
        )

    subscription = ProviderSubscription(
        provider_id=current_user.id,
        plan_id=plan.id,
        amount=plan.price,
        payment_status="pending",
        subscription_status="pending"
    )

    db.add(subscription)
    db.commit()
    db.refresh(subscription)

    return {
        "message": "Subscription purchase initiated. Complete payment to activate.",
        "subscription_id": subscription.id,
        "provider_id": current_user.id,
        "plan_id": plan.id,
        "plan_name": plan.plan_name,
        "amount": subscription.amount,
        "payment_status": subscription.payment_status,
        "subscription_status": subscription.subscription_status
    }

@router.get("/my/purchased")
def get_my_purchased_subscriptions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    verify_service_provider(current_user)

    subscriptions = db.query(
        ProviderSubscription,
        SubscriptionPlan
    ).join(
        SubscriptionPlan,
        ProviderSubscription.plan_id == SubscriptionPlan.id
    ).filter(
        ProviderSubscription.provider_id == current_user.id
    ).order_by(
        ProviderSubscription.id.desc()
    ).all()

    result = []

    for subscription, plan in subscriptions:

        result.append({
            "subscription_id": subscription.id,
            "provider_id": subscription.provider_id,

            "plan_id": plan.id,
            "plan_name": plan.plan_name,
            "description": plan.description,
            "features": plan.features,
            "duration_days": plan.duration_days,

            "amount": subscription.amount,
            "payment_status": subscription.payment_status,
            "subscription_status": subscription.subscription_status,
            "payment_reference": subscription.payment_reference,

            "start_date": subscription.start_date,
            "expiry_date": subscription.expiry_date,
            "created_at": subscription.created_at
        })

    return {
        "total": len(result),
        "subscriptions": result
    }
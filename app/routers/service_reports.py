from datetime import datetime, timedelta, time, timezone
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, or_

from app.database import get_db
from app.dependencies import get_current_user

from app.models.user import User
from app.models.provider_subscription import ProviderSubscription
from app.models.subscription import SubscriptionPlan
from app.models.category import Category
from app.models.commission import CategoryCommission


router = APIRouter(
    prefix="/provider-report",
    tags=["Service Provider Report"]
)


# =====================================================
# SUPER ADMIN VALIDATION
# =====================================================

def check_super_admin(user):

    if user.account_type != "superadmin":
        raise HTTPException(
            status_code=403,
            detail="Only Super Admin can access this report"
        )


# =====================================================
# COMMISSION DETAILS
# =====================================================

def get_provider_commission(db: Session, user: User):

    if not user.service_category:
        return {
            "category_id": None,
            "category_name": None,
            "commission_rate": 0,
            "commission_percentage": 0,
            "commission_type": None,
            "commission_active": False
        }

    category_record = db.query(Category).filter(
        func.lower(Category.name) ==
        user.service_category.strip().lower()
    ).first()

    if not category_record:
        return {
            "category_id": None,
            "category_name": user.service_category,
            "commission_rate": 0,
            "commission_percentage": 0,
            "commission_type": None,
            "commission_active": False
        }

    commission = db.query(CategoryCommission).filter(
        CategoryCommission.category_id == category_record.id
    ).first()

    if not commission:
        return {
            "category_id": category_record.id,
            "category_name": category_record.name,
            "commission_rate": 0,
            "commission_percentage": 0,
            "commission_type": None,
            "commission_active": False
        }

    return {
        "category_id": category_record.id,
        "category_name": category_record.name,
        "commission_rate": commission.rate,
        "commission_percentage": commission.percentage,
        "commission_type": commission.commission_type,
        "commission_active": commission.is_active
    }


# =====================================================
# SINGLE PROVIDER REPORT API
# =====================================================

@router.get("")
def provider_report(

    period: str = Query(
        "overall",
        pattern="^(overall|today|recently_added)$"
    ),

    search: str = None,

    category: str = None,

    subscription_type: str = Query(
        "all",
        pattern="^(all|subscribed|free)$"
    ),

    account_status: str = Query(
        "all",
        pattern="^(all|active|inactive)$"
    ),

    db: Session = Depends(get_db),

    current_user: User = Depends(get_current_user)

):

    # -------------------------------------------------
    # CHECK SUPER ADMIN
    # -------------------------------------------------

    check_super_admin(current_user)

    # -------------------------------------------------
    # IST DATE CALCULATION
    # -------------------------------------------------

    ist = ZoneInfo("Asia/Kolkata")

    today = datetime.now(ist).date()

    today_start = datetime.combine(
        today,
        time.min,
        tzinfo=ist
    ).astimezone(
        timezone.utc
    ).replace(tzinfo=None)

    tomorrow_start = today_start + timedelta(days=1)

    # Last 7 calendar days, including today
    last_7_days_start = today_start - timedelta(days=6)

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    # -------------------------------------------------
    # ACTIVE SUBSCRIPTION CONDITION
    # -------------------------------------------------

    active_subscription = db.query(
        ProviderSubscription.id
    ).filter(

        ProviderSubscription.provider_id == User.id,

        func.lower(
            ProviderSubscription.subscription_status
        ) == "active",

        func.lower(
            ProviderSubscription.payment_status
        ).in_([
            "paid",
            "success",
            "successful"
        ]),

        or_(
            ProviderSubscription.expiry_date.is_(None),
            ProviderSubscription.expiry_date >= now
        )

    ).exists()

    # -------------------------------------------------
    # BASE PROVIDER QUERY
    # -------------------------------------------------

    query = db.query(User).filter(
        User.account_type == "service_provider"
    )

    # -------------------------------------------------
    # PERIOD FILTER
    # -------------------------------------------------

    if period == "today":

        query = query.filter(
            User.created_at >= today_start,
            User.created_at < tomorrow_start
        )

    elif period == "recently_added":

        query = query.filter(
            User.created_at >= last_7_days_start,
            User.created_at < tomorrow_start
        )

    # overall = no date restriction

    # -------------------------------------------------
    # SEARCH FILTER
    # -------------------------------------------------

    if search and search.strip():

        value = f"%{search.strip()}%"

        query = query.filter(
            or_(
                User.name.ilike(value),
                User.business_name.ilike(value),
                User.email.ilike(value),
                User.phone.ilike(value)
            )
        )

    # -------------------------------------------------
    # CATEGORY FILTER
    # -------------------------------------------------

    if category and category.strip():

        query = query.filter(
            User.service_category.ilike(
                f"%{category.strip()}%"
            )
        )

    # -------------------------------------------------
    # SUBSCRIPTION FILTER
    # -------------------------------------------------

    if subscription_type == "subscribed":

        query = query.filter(
            active_subscription
        )

    elif subscription_type == "free":

        query = query.filter(
            ~active_subscription
        )

    # -------------------------------------------------
    # ACCOUNT STATUS FILTER
    # -------------------------------------------------

    if account_status == "active":

        query = query.filter(
            User.is_active.is_(True)
        )

    elif account_status == "inactive":

        query = query.filter(
            User.is_active.is_(False)
        )

    # -------------------------------------------------
    # SUMMARY COUNTS
    # -------------------------------------------------

    total_providers = query.count()

    subscribed_providers = query.filter(
        active_subscription
    ).count()

    free_providers = (
        total_providers - subscribed_providers
    )

    # Overall today count (independent of filters)
    today_added = db.query(User).filter(
        User.account_type == "service_provider",
        User.created_at >= today_start,
        User.created_at < tomorrow_start
    ).count()

    # Overall last 7 days count (independent of filters)
    recent_added = db.query(User).filter(
        User.account_type == "service_provider",
        User.created_at >= last_7_days_start,
        User.created_at < tomorrow_start
    ).count()

    # -------------------------------------------------
    # FETCH PROVIDERS
    # -------------------------------------------------

    users = query.order_by(
        User.created_at.desc()
    ).all()

    providers = []

    # -------------------------------------------------
    # PROVIDER DETAILS
    # -------------------------------------------------

    for user in users:

        # Latest subscription
        latest = db.query(
            ProviderSubscription
        ).filter(
            ProviderSubscription.provider_id == user.id
        ).order_by(
            ProviderSubscription.id.desc()
        ).first()

        plan = None

        if latest:

            plan = db.query(
                SubscriptionPlan
            ).filter(
                SubscriptionPlan.id == latest.plan_id
            ).first()

        # Check current active subscription
        is_subscribed = db.query(
            ProviderSubscription.id
        ).filter(

            ProviderSubscription.provider_id == user.id,

            func.lower(
                ProviderSubscription.subscription_status
            ) == "active",

            func.lower(
                ProviderSubscription.payment_status
            ).in_([
                "paid",
                "success",
                "successful"
            ]),

            or_(
                ProviderSubscription.expiry_date.is_(None),
                ProviderSubscription.expiry_date >= now
            )

        ).first() is not None

        # Commission details
        commission_details = get_provider_commission(
            db,
            user
        )

        providers.append({

            "provider_id": user.id,

            "provider_name": user.name,

            "business_name": user.business_name,

            "phone": user.phone,

            "email": user.email,

            "category": user.service_category,

            "subscription_type": (
                "Subscribed"
                if is_subscribed
                else "Free"
            ),

            "subscription_plan": (
                plan.plan_name if plan else None
            ),

            "subscription_amount": (
                latest.amount if latest else None
            ),

            "payment_status": (
                latest.payment_status if latest else None
            ),

            "subscription_status": (
                latest.subscription_status if latest else None
            ),

            "subscription_start_date": (
                latest.start_date if latest else None
            ),

            "subscription_expiry_date": (
                latest.expiry_date if latest else None
            ),

            "commission": commission_details,

            "registration_date": user.created_at,

            "account_status": (
                "Active" if user.is_active else "Inactive"
            )

        })

    # -------------------------------------------------
    # NO PROVIDER FOUND HANDLING
    # -------------------------------------------------

    if not providers:

        if period == "today":

            message = "No service providers registered today"

        elif period == "recently_added":

            message = (
                "No recently added service providers found "
                "in the last 7 days"
            )

        else:

            message = "No service providers found"

        # If additional filters are responsible for no results
        if (
            search
            or category
            or subscription_type != "all"
            or account_status != "all"
        ):

            message = (
                "No service providers found matching "
                "the selected filters"
            )

        return {

            "message": message,

            "filters": {
                "period": period,
                "search": search,
                "category": category,
                "subscription_type": subscription_type,
                "account_status": account_status
            },

            "summary": {
                "total_service_providers": 0,
                "subscribed_providers": 0,
                "free_providers": 0,
                "recently_added_last_7_days": recent_added,
                "added_today": today_added
            },

            "total_records": 0,

            "providers": []

        }

    # -------------------------------------------------
    # SUCCESS RESPONSE
    # -------------------------------------------------

    return {

        "message": "Service provider report fetched successfully",

        "filters": {
            "period": period,
            "search": search,
            "category": category,
            "subscription_type": subscription_type,
            "account_status": account_status
        },

        "summary": {
            "total_service_providers": total_providers,
            "subscribed_providers": subscribed_providers,
            "free_providers": free_providers,
            "recently_added_last_7_days": recent_added,
            "added_today": today_added
        },

        "total_records": len(providers),

        "providers": providers

    }

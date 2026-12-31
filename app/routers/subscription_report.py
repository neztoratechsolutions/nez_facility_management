
from datetime import datetime, timedelta, time, timezone
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_, func

from app.database import get_db
from app.dependencies import get_current_user

from app.models.user import User
from app.models.provider_subscription import ProviderSubscription
from app.models.subscription import SubscriptionPlan


router = APIRouter(
    prefix="/subscription-report",
    tags=["Subscription Report"]
)



def check_super_admin(user):

    if user.account_type != "superadmin":
        raise HTTPException(status_code=403,
                            detail="Only Super Admin can access this report")



@router.get("")
def subscription_report(

    period: str = Query(
        "overall",
        pattern="^(overall|today|recently_added|this_month)$"
    ),
    search: str = None,


    category: str = None,

    subscription_status: str = None,

    payment_status: str = None,

    db: Session = Depends(get_db),

    current_user: User = Depends(get_current_user)

):



    check_super_admin(current_user)

    ist = ZoneInfo("Asia/Kolkata")

    current_date = datetime.now(ist).date()

    today_start = datetime.combine(
        current_date,
        time.min,
        tzinfo=ist
    ).astimezone(
        timezone.utc
    ).replace(tzinfo=None)

    tomorrow_start = today_start + timedelta(days=1)

    recently_start = today_start - timedelta(days=6)

    month_start_date = current_date.replace(day=1)

    month_start = datetime.combine(
        month_start_date,
        time.min,
        tzinfo=ist
    ).astimezone(
        timezone.utc
    ).replace(tzinfo=None)

    if current_date.month == 12:

        next_month_date = current_date.replace(
            year=current_date.year + 1,
            month=1,
            day=1
        )

    else:

        next_month_date = current_date.replace(
            month=current_date.month + 1,
            day=1
        )

    next_month_start = datetime.combine(
        next_month_date,
        time.min,
        tzinfo=ist
    ).astimezone(
        timezone.utc
    ).replace(tzinfo=None)


    query = db.query(
        ProviderSubscription
    ).join(
        User,
        User.id == ProviderSubscription.provider_id
    )


    if search and search.strip():

        value = f"%{search.strip()}%"

        query = query.filter(
            or_(
                User.name.ilike(value),
                User.business_name.ilike(value),
                User.email.ilike(value),
                User.phone.ilike(value),
                ProviderSubscription.payment_reference.ilike(value)
            )
        )


    if category and category.strip():

        query = query.filter(
            User.service_category.ilike(
                f"%{category.strip()}%"
            )
        )

    if subscription_status and subscription_status.strip():

        query = query.filter(
            func.lower(
                ProviderSubscription.subscription_status
            ) == subscription_status.strip().lower()
        )


    if payment_status and payment_status.strip():

        query = query.filter(
            func.lower(
                ProviderSubscription.payment_status
            ) == payment_status.strip().lower()
        )




    overall_count = query.count()

  
    today_count = query.filter(
        ProviderSubscription.created_at >= today_start,
        ProviderSubscription.created_at < tomorrow_start
    ).count()


    recently_count = query.filter(
        ProviderSubscription.created_at >= recently_start,
        ProviderSubscription.created_at < tomorrow_start
    ).count()


    this_month_count = query.filter(
        ProviderSubscription.created_at >= month_start,
        ProviderSubscription.created_at < next_month_start
    ).count()



    filtered_query = query

    if period == "today":

        filtered_query = filtered_query.filter(
            ProviderSubscription.created_at >= today_start,
            ProviderSubscription.created_at < tomorrow_start
        )

    elif period == "recently_added":

        filtered_query = filtered_query.filter(
            ProviderSubscription.created_at >= recently_start,
            ProviderSubscription.created_at < tomorrow_start
        )

    elif period == "this_month":

        filtered_query = filtered_query.filter(
            ProviderSubscription.created_at >= month_start,
            ProviderSubscription.created_at < next_month_start
        )


    subscriptions = filtered_query.order_by(
        ProviderSubscription.created_at.desc()
    ).all()



    subscription_details = []

    for subscription in subscriptions:

 
        provider = db.query(
            User
        ).filter(
            User.id == subscription.provider_id
        ).first()

     
        plan = db.query(
            SubscriptionPlan
        ).filter(
            SubscriptionPlan.id == subscription.plan_id
        ).first()

        subscription_details.append({

            "subscription_id": subscription.id,

            "provider_id": subscription.provider_id,

            "provider_name": (
                provider.name if provider else None
            ),

            "business_name": (
                provider.business_name if provider else None
            ),

            "phone": (
                provider.phone if provider else None
            ),

            "email": (
                provider.email if provider else None
            ),

            "category": (
                provider.service_category if provider else None
            ),

            "plan_id": subscription.plan_id,

            "plan_name": (
                plan.plan_name if plan else None
            ),

            "amount": subscription.amount,

            "payment_status": subscription.payment_status,

            "payment_reference": subscription.payment_reference,

            "subscription_status": subscription.subscription_status,

            "start_date": subscription.start_date,

            "expiry_date": subscription.expiry_date,

            "subscription_created_at": subscription.created_at

        })



    if not subscription_details:

        if period == "today":

            message = "No subscriptions created today"

        elif period == "recently_added":

            message = (
                "No subscriptions created in the last 7 days"
            )

        elif period == "this_month":

            message = (
                "No subscriptions created this month"
            )

        else:

            message = "No subscriptions found"

 
        if (
            search
            or category
            or subscription_status
            or payment_status
        ):

            message = (
                "No subscriptions found matching "
                "the selected filters"
            )

        return {

            "message": message,

            "filters": {
                "period": period,
                "search": search,
                "category": category,
                "subscription_status": subscription_status,
                "payment_status": payment_status
            },

            "summary": {
                "overall_subscriptions": overall_count,
                "today_subscriptions": today_count,
                "recently_added_last_7_days": recently_count,
                "this_month_subscriptions": this_month_count
            },

            "total_records": 0,

            "subscriptions": []

        }

 

    return {

        "message": "Subscription report fetched successfully",

        "filters": {
            "period": period,
            "search": search,
            "category": category,
            "subscription_status": subscription_status,
            "payment_status": payment_status
        },

        "summary": {
            "overall_subscriptions": overall_count,
            "today_subscriptions": today_count,
            "recently_added_last_7_days": recently_count,
            "this_month_subscriptions": this_month_count
        },

        "total_records": len(subscription_details),

        "subscriptions": subscription_details

    }


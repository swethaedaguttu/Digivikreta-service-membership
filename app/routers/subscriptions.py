from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.services.subscription_service import get_active_subscription

router = APIRouter(prefix="/subscriptions", tags=["Subscriptions"])


@router.post("", response_model=schemas.SubscriptionRead, status_code=status.HTTP_201_CREATED)
def create_subscription(payload: schemas.SubscriptionCreate, db: Session = Depends(get_db)):
    member = db.get(models.Member, payload.member_id)
    if not member:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Member not found.")

    plan = db.get(models.Plan, payload.plan_id)
    if not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan not found.")

    # Basic guard to prevent overlapping subscriptions
    overlapping = get_active_subscription(db, payload.member_id, payload.start_date)
    if overlapping:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Member already has an active subscription for the given start date.",
        )

    end_date = payload.start_date + timedelta(days=plan.duration_days - 1)
    subscription = models.Subscription(
        member_id=payload.member_id,
        plan_id=payload.plan_id,
        start_date=payload.start_date,
        end_date=end_date,
    )
    db.add(subscription)
    db.commit()
    db.refresh(subscription)
    return subscription




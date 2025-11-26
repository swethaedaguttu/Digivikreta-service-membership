from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.services.subscription_service import get_active_subscription

router = APIRouter(prefix="/members", tags=["Members"])


@router.post("", response_model=schemas.MemberRead, status_code=status.HTTP_201_CREATED)
def create_member(member: schemas.MemberCreate, db: Session = Depends(get_db)):
    existing = db.execute(
        select(models.Member).where(models.Member.phone == member.phone)
    ).scalar_one_or_none()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A member with this phone already exists.",
        )

    db_member = models.Member(
        name=member.name,
        phone=member.phone,
        status=member.status or "active",
    )
    db.add(db_member)
    db.commit()
    db.refresh(db_member)
    return db_member


@router.get("", response_model=list[schemas.MemberRead])
def list_members(
    status_filter: str | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
):
    stmt = select(models.Member)
    if status_filter:
        stmt = stmt.where(models.Member.status == status_filter)

    members = db.execute(stmt.order_by(models.Member.id)).scalars().all()
    return members


@router.get(
    "/{member_id}/current-subscription",
    response_model=schemas.SubscriptionRead,
)
def get_member_current_subscription(member_id: int, db: Session = Depends(get_db)):
    member = db.get(models.Member, member_id)
    if not member:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Member not found.")

    subscription = get_active_subscription(db, member_id)
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active subscription for this member.",
        )
    subscription.plan = subscription.plan or db.get(models.Plan, subscription.plan_id)
    return subscription


@router.get(
    "/{member_id}/attendance",
    response_model=list[schemas.AttendanceRead],
)
def member_attendance(member_id: int, db: Session = Depends(get_db)):
    member = db.get(models.Member, member_id)
    if not member:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Member not found.")

    records = (
        db.execute(
            select(models.Attendance)
            .where(models.Attendance.member_id == member_id)
            .order_by(models.Attendance.check_in_time.desc())
        )
        .scalars()
        .all()
    )
    return records


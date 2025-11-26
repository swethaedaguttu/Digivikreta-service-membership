from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.services.subscription_service import get_active_subscription

router = APIRouter(prefix="/attendance", tags=["Attendance"])


@router.post("/check-in", response_model=schemas.AttendanceRead)
def check_in(payload: schemas.AttendanceCheckInRequest, db: Session = Depends(get_db)):
    member = db.get(models.Member, payload.member_id)
    if not member:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Member not found.")

    subscription = get_active_subscription(db, payload.member_id)
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No active subscription for this member.",
        )

    record = models.Attendance(
        member_id=payload.member_id,
        check_in_time=datetime.utcnow(),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db

router = APIRouter(prefix="/plans", tags=["Plans"])


@router.post("", response_model=schemas.PlanRead, status_code=status.HTTP_201_CREATED)
def create_plan(plan: schemas.PlanCreate, db: Session = Depends(get_db)):
    existing = db.execute(
        select(models.Plan).where(models.Plan.name == plan.name)
    ).scalar_one_or_none()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A plan with this name already exists.",
        )

    db_plan = models.Plan(**plan.model_dump())
    db.add(db_plan)
    db.commit()
    db.refresh(db_plan)
    return db_plan


@router.get("", response_model=list[schemas.PlanRead])
def list_plans(db: Session = Depends(get_db)):
    plans = db.execute(select(models.Plan).order_by(models.Plan.id)).scalars().all()
    return plans



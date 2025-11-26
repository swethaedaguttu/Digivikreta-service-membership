from datetime import date
from typing import Optional

from sqlalchemy import and_, select
from sqlalchemy.orm import Session

from app import models


def get_active_subscription(
    db: Session, member_id: int, reference_date: Optional[date] = None
) -> Optional[models.Subscription]:
    """Return the active subscription if start_date <= reference_date <= end_date."""
    reference_date = reference_date or date.today()

    stmt = select(models.Subscription).where(
        and_(
            models.Subscription.member_id == member_id,
            models.Subscription.start_date <= reference_date,
            models.Subscription.end_date >= reference_date,
        )
    )
    return db.execute(stmt).scalars().first()



from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, PositiveInt


class MemberBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    phone: str = Field(..., min_length=5, max_length=20)


class MemberCreate(MemberBase):
    status: str = Field(default="active")


class MemberRead(MemberBase):
    id: int
    status: str
    join_date: date
    total_check_ins: int

    model_config = ConfigDict(from_attributes=True)


class PlanBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=80)
    price: float = Field(..., gt=0)
    duration_days: PositiveInt


class PlanCreate(PlanBase):
    pass


class PlanRead(PlanBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class SubscriptionCreate(BaseModel):
    member_id: int
    plan_id: int
    start_date: date


class SubscriptionRead(BaseModel):
    id: int
    member_id: int
    plan_id: int
    start_date: date
    end_date: date
    plan: Optional[PlanRead] = None

    model_config = ConfigDict(from_attributes=True)


class AttendanceCheckInRequest(BaseModel):
    member_id: int


class AttendanceRead(BaseModel):
    id: int
    member_id: int
    check_in_time: datetime

    model_config = ConfigDict(from_attributes=True)


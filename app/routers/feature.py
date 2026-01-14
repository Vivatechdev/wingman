from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date
from ..database import get_db
from ..models import User, DailyUsage, Plan

router = APIRouter()

@router.post("/v1/feature/use")
def use_feature(user_email: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == user_email).first()
    if not user:
        # Create user if not exists for demo
        user = User(email=user_email)
        db.add(user)
        db.commit()
        db.refresh(user)

    today = date.today()
    usage = db.query(DailyUsage).filter(DailyUsage.user_id == user.id, DailyUsage.date == today).first()

    if not usage:
        usage = DailyUsage(user_id=user.id, date=today, count=0)
        db.add(usage)
        db.commit()
        db.refresh(usage)

    if user.plan == Plan.FREE:
        if usage.count >= 3:
            raise HTTPException(status_code=403, detail="Daily limit exceeded for Free plan")

    # Atomic increment
    usage.count = DailyUsage.count + 1
    db.commit()
    db.refresh(usage)

    return {
        "message": "Feature used successfully",
        "plan": user.plan.value,
        "usage_today": usage.count
    }

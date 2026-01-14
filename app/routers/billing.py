from fastapi import APIRouter, Depends, HTTPException, Request, Header
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User, Plan
from ..stripe_helpers import create_customer, create_checkout_session, create_portal_session
import stripe
import os

router = APIRouter()

@router.post("/v1/billing/checkout")
def create_checkout(user_email: str, db: Session = Depends(get_db)):
    # Find user
    user = db.query(User).filter(User.email == user_email).first()
    if not user:
        # Create user if not exists for demo purposes
        user = User(email=user_email)
        db.add(user)
        db.commit()
        db.refresh(user)

    # Add Stripe customer creation on first upgrade
    if not user.stripe_customer_id:
        customer = create_customer(user.email)
        user.stripe_customer_id = customer.id
        db.commit()

    # Get Price ID from env
    price_id = os.getenv("STRIPE_PRICE_ID")
    if not price_id:
        raise HTTPException(status_code=500, detail="STRIPE_PRICE_ID not configured")

    base_url = os.getenv("BASE_URL", "http://localhost:8000")

    session = create_checkout_session(
        customer_id=user.stripe_customer_id,
        price_id=price_id,
        success_url=f"{base_url}/success",
        cancel_url=f"{base_url}/cancel",
    )
    return {"checkout_url": session.url}

@router.post("/v1/billing/portal")
def portal(user_email: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == user_email).first()
    if not user or not user.stripe_customer_id:
        raise HTTPException(status_code=400, detail="User not found or not a stripe customer")

    base_url = os.getenv("BASE_URL", "http://localhost:8000")

    session = create_portal_session(
        customer_id=user.stripe_customer_id,
        return_url=f"{base_url}/"
    )
    return {"portal_url": session.url}

@router.post("/v1/stripe/webhook")
async def stripe_webhook(request: Request, stripe_signature: str = Header(None), db: Session = Depends(get_db)):
    payload = await request.body()
    endpoint_secret = os.getenv("STRIPE_WEBHOOK_SECRET")

    try:
        event = stripe.Webhook.construct_event(
            payload, stripe_signature, endpoint_secret
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError as e:
        raise HTTPException(status_code=400, detail="Invalid signature")

    if event['type'] == 'customer.subscription.updated':
        subscription = event['data']['object']
        handle_subscription_change(subscription, db)
    elif event['type'] == 'customer.subscription.deleted':
        subscription = event['data']['object']
        handle_subscription_deleted(subscription, db)

    return {"status": "success"}

def handle_subscription_change(subscription, db: Session):
    customer_id = subscription['customer']
    status = subscription['status']

    user = db.query(User).filter(User.stripe_customer_id == customer_id).first()
    if user:
        # Simple logic: if active or trialing, set to PRO, else FREE
        if status in ['active', 'trialing']:
            user.plan = Plan.PRO
        else:
            user.plan = Plan.FREE
        db.commit()

def handle_subscription_deleted(subscription, db: Session):
    customer_id = subscription['customer']
    user = db.query(User).filter(User.stripe_customer_id == customer_id).first()
    if user:
        user.plan = Plan.FREE
        db.commit()

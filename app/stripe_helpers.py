import stripe
import os
from dotenv import load_dotenv

load_dotenv()

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

def create_customer(email: str):
    try:
        return stripe.Customer.create(email=email)
    except Exception as e:
        print(f"Error creating customer: {e}")
        raise e

def create_checkout_session(customer_id: str, price_id: str, success_url: str, cancel_url: str):
    try:
        return stripe.checkout.Session.create(
            customer=customer_id,
            payment_method_types=['card'],
            line_items=[{
                'price': price_id,
                'quantity': 1,
            }],
            mode='subscription',
            success_url=success_url,
            cancel_url=cancel_url,
        )
    except Exception as e:
        print(f"Error creating checkout session: {e}")
        raise e

def create_portal_session(customer_id: str, return_url: str):
    try:
        return stripe.billing_portal.Session.create(
            customer=customer_id,
            return_url=return_url,
        )
    except Exception as e:
        print(f"Error creating portal session: {e}")
        raise e

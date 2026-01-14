# Stripe Subscription Demo

This is a FastAPI application demonstrating Stripe subscription integration with Free and Pro plans.

## Features

- **Plans**: Free (default) and Pro.
- **Subscription Management**: Upgrade to Pro via Stripe Checkout, manage via Stripe Customer Portal.
- **Webhooks**: Syncs subscription status from Stripe to local database.
- **Usage Limits**: Free plan is limited to 3 API calls per day. Pro plan has no limit.

## Setup

1.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Environment Variables**:
    Create a `.env` file in the root directory or set the following environment variables:

    - `STRIPE_SECRET_KEY`: Your Stripe Secret API Key (e.g., `sk_test_...`).
    - `STRIPE_PRICE_ID`: The Price ID for the Pro plan (e.g., `price_...`).
    - `STRIPE_WEBHOOK_SECRET`: The signing secret for your Stripe webhook endpoint (e.g., `whsec_...`).

3.  **Run the application**:
    ```bash
    uvicorn app.main:app --reload
    ```

## API Endpoints

### Billing

-   **POST /v1/billing/checkout**
    -   Query Param: `user_email`
    -   Creates a Stripe Checkout Session for upgrading to Pro.
    -   Returns: `{"checkout_url": "..."}`

-   **POST /v1/billing/portal**
    -   Query Param: `user_email`
    -   Creates a Stripe Billing Portal Session.
    -   Returns: `{"portal_url": "..."}`

-   **POST /v1/stripe/webhook**
    -   Handles Stripe webhooks (`customer.subscription.updated`, `customer.subscription.deleted`).

### Feature

-   **POST /v1/feature/use**
    -   Query Param: `user_email`
    -   Simulates using a feature.
    -   **Free Plan**: Limited to 3 uses per day.
    -   **Pro Plan**: Unlimited.

from fastapi import FastAPI
from .database import engine, Base
from .routers import billing, feature

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Stripe Subscription Demo")

app.include_router(billing.router)
app.include_router(feature.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Stripe Subscription Demo"}

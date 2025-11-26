from fastapi import FastAPI

from .database import init_db
from .routers import attendance, members, plans, subscriptions

init_db()

app = FastAPI(title="Service Membership API", version="1.0.0")

app.include_router(members.router)
app.include_router(plans.router)
app.include_router(subscriptions.router)
app.include_router(attendance.router)


@app.get("/health")
def health_check():
    return {"status": "ok"}



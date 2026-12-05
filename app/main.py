from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from app.api.platform_admin import router as platform_admin_router
from app.api.organization import router as organization_router
from app.database.dependencies import get_db


app = FastAPI(
    title="RFP Tender Assistant API",
    description="API for the AI-powered RFP and Tender Response Assistant",
    version="1.0.0"
)
app.include_router(platform_admin_router)
app.include_router(organization_router)

@app.get("/")
def root():
    return {
        "message": "Welcome to RFP Tender Assistant API",
        "status": "running"
    }


@app.get("/db_connection")
def db_conn_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))

        return {
            "status": "Success",
            "database": "connected",
            "message": "API and MySQL are working successfully"
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database connection is unavailable"
        )

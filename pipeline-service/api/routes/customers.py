from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
import logging

from database import get_db
from models.customer import Customer
from schema.customer import (
    CustomerResponse,
    IngestResponse,
    PaginatedResponse
)
from services.ingestion import ingest_data

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/health")
def health_check():
    return {"status": "healthy"}


@router.post("/ingest", response_model=IngestResponse)
def ingest_customers(db: Session = Depends(get_db)):
    try:
        result = ingest_data(db)

        if result["status"] == "error":
            logger.error(result.get("message"))

            return IngestResponse(
                status="error",
                records_processed=0,
                message=result.get("message")
            )

        return IngestResponse(
            status="success",
            records_processed=result["records_processed"]
        )

    except Exception as e:
        logger.error(str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/customers", response_model=PaginatedResponse)
def get_customers(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    try:
        total = db.query(func.count(Customer.customer_id)).scalar()

        offset = (page - 1) * limit

        customers = (
            db.query(Customer)
            .offset(offset)
            .limit(limit)
            .all()
        )

        customer_list = [
            CustomerResponse(
                customer_id=c.customer_id,
                first_name=c.first_name,
                last_name=c.last_name,
                email=c.email,
                phone=c.phone,
                address=c.address,
                date_of_birth=str(c.date_of_birth)
                if c.date_of_birth else None,
                account_balance=float(c.account_balance),
                created_at=c.created_at.isoformat()
                if c.created_at else ""
            )
            for c in customers
        ]

        return PaginatedResponse(
            data=customer_list,
            total=total,
            page=page,
            limit=limit,
            has_next=(offset + limit) < total
        )

    except Exception as e:
        logger.error(str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/customers/{customer_id}",
    response_model=CustomerResponse
)
def get_customer(
    customer_id: str,
    db: Session = Depends(get_db)
):
    customer = (
        db.query(Customer)
        .filter(Customer.customer_id == customer_id)
        .first()
    )

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return CustomerResponse(
        customer_id=customer.customer_id,
        first_name=customer.first_name,
        last_name=customer.last_name,
        email=customer.email,
        phone=customer.phone,
        address=customer.address,
        date_of_birth=str(customer.date_of_birth)
        if customer.date_of_birth else None,
        account_balance=float(customer.account_balance),
        created_at=customer.created_at.isoformat()
        if customer.created_at else ""
    )
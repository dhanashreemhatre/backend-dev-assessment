from fastapi import FastAPI
import logging

from database import Base, engine
from api.routes.customers import router as customer_router

logging.basicConfig(level=logging.INFO)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Customer Data Pipeline",
    version="1.0.0"
)

app.include_router(
    customer_router,
    prefix="/api",
    tags=["Customers"]
)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

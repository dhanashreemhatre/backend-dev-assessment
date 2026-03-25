import requests
from sqlalchemy.orm import Session
from sqlalchemy import func
from models.customer import Customer
from datetime import datetime

FLASK_API_URL = "http://mock-server:5000/api"

def fetch_all_customers_from_flask():
    """Fetch all customers from Flask with pagination"""
    all_customers = []
    page = 1
    limit = 10
    
    while True:
        try:
            response = requests.get(
                f"{FLASK_API_URL}/customers",
                params={"page": page, "limit": limit},
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            
            if not data.get("data"):
                break
            
            all_customers.extend(data["data"])
            
            if len(all_customers) >= data["total"]:
                break
            
            page += 1
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to fetch from Flask: {str(e)}")
    
    return all_customers

def parse_customer_data(customer_data: dict):
    """Parse and validate customer data"""
    return {
        "customer_id": customer_data.get("customer_id"),
        "first_name": customer_data.get("first_name"),
        "last_name": customer_data.get("last_name"),
        "email": customer_data.get("email"),
        "phone": customer_data.get("phone"),
        "address": customer_data.get("address"),
        "date_of_birth": customer_data.get("date_of_birth"),
        "account_balance": customer_data.get("account_balance", 0),
        "created_at": customer_data.get("created_at", datetime.utcnow().isoformat())
    }

def upsert_customers(db: Session, customers_data: list):
    """Upsert customers into database"""
    processed_count = 0
    
    for customer_data in customers_data:
        try:
            parsed_data = parse_customer_data(customer_data)
            
            # Check if customer exists
            existing_customer = db.query(Customer).filter(
                Customer.customer_id == parsed_data["customer_id"]
            ).first()
            
            if existing_customer:
                # Update existing customer
                for key, value in parsed_data.items():
                    if key != "customer_id":
                        setattr(existing_customer, key, value)
            else:
                # Create new customer
                new_customer = Customer(**parsed_data)
                db.add(new_customer)
            
            processed_count += 1
        except Exception as e:
            print(f"Error processing customer {customer_data.get('customer_id')}: {str(e)}")
            continue
    
    db.commit()
    return processed_count

def ingest_data(db: Session):
    """Main ingestion function"""
    try:
        # Fetch all customers from Flask
        customers = fetch_all_customers_from_flask()
        
        # Upsert into database
        processed = upsert_customers(db, customers)
        
        return {
            "status": "success",
            "records_processed": processed,
            "total_records": len(customers)
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

# Customer Data Pipeline - Backend Assessment

A complete data pipeline system with 3 Docker services: Flask mock server, FastAPI data ingestion service, and PostgreSQL database.

## Architecture

```
Flask API (Port 5000)    →    FastAPI Pipeline (Port 8000)    →    PostgreSQL (Port 5432)
 ├─ Mock customer data      ├─ Data ingestion                  ├─ Persistent storage
 ├─ Pagination support      ├─ Upsert logic                    └─ 21 customer records
 └─ 21 customer records     └─ Query endpoints
```

## Prerequisites

- Docker Desktop (running)
- Docker Compose
- Python 3.10+ (for local development only)
- Git
- `uv` (for local development only: `pip install uv`)

Verify Docker setup:

```bash
docker --version
docker-compose --version
```

**Note:** Docker handles all dependencies automatically with `uv`. Local `uv` installation is optional for development workflows.

## Project Structure

```
backend-assessment/
├── docker-compose.yml
├── README.md
├── mock-server/
│   ├── app.py
│   ├── pyproject.toml
│   ├── uv.lock
│   ├── Dockerfile
│   └── data/
│       └── customers.json
└── pipeline-service/
    ├── main.py
    ├── database.py
    ├── pyproject.toml
    ├── uv.lock
    ├── Dockerfile
    ├── models/
    │   ├── __init__.py
    │   └── customer.py
    └── services/
        ├── __init__.py
        └── ingestion.py
```

## Dependency Management with `uv`

This project uses **`uv`** for fast, reliable Python package management:

- **`pyproject.toml`** - Project configuration with dependencies
- **`uv.lock`** - Lock file for reproducible builds
- **Docker** - Automatically uses `uv` for installation (no extra setup needed)

### Local Development (Optional)

If developing locally, install `uv`:

```bash
pip install uv
cd mock-server
uv sync  # Installs dependencies into virtual environment

cd ../pipeline-service
uv sync
```

Then run services:

```bash
uv run python app.py          # mock-server
uv run uvicorn main:app       # pipeline-service
```

## Quick Start

### 1. Clone/Navigate to Project

```bash
cd backend-assessment
```

### 2. Build and Start Services

```bash
# Build images and start all services
docker-compose up -d

# Check service status
docker-compose ps

# View logs
docker-compose logs -f
```

### 3. Setup Complete (2-3 minutes)

Services will be available at:

- Flask Mock Server: `http://localhost:5000`
- FastAPI Pipeline: `http://localhost:8000`
- PostgreSQL: `localhost:5432`

## API Testing

### Flask Mock Server (Port 5000)

#### 1. Health Check

```bash
curl http://localhost:5000/api/health
```

#### 2. Get Paginated Customers

```bash
# First 5 customers
curl "http://localhost:5000/api/customers?page=1&limit=5"

# Next 5 customers
curl "http://localhost:5000/api/customers?page=2&limit=5"
```

#### 3. Get Specific Customer

```bash
curl http://localhost:5000/api/customers/CUST001
```

### FastAPI Pipeline (Port 8000)

#### 1. Health Check

```bash
curl http://localhost:8000/api/health
```

#### 2. Ingest Data from Flask to PostgreSQL

```bash
curl -X POST http://localhost:8000/api/ingest
```

Expected Response:

```json
{
  "status": "success",
  "records_processed": 21
}
```

#### 3. Query Customers from PostgreSQL

```bash
# Get paginated customers
curl "http://localhost:8000/api/customers?page=1&limit=5"

# Next page
curl "http://localhost:8000/api/customers?page=2&limit=5"
```

#### 4. Get Specific Customer from Database

```bash
curl http://localhost:8000/api/customers/CUST001
```

## Test Sequence

Complete test workflow:

```bash
# 1. Verify all services are running
docker-compose ps

# 2. Check Flask health
echo "=== Flask Health Check ==="
curl http://localhost:5000/api/health

# 3. Fetch customers from Flask
echo -e "\n=== Flask Customers (Page 1) ==="
curl "http://localhost:5000/api/customers?page=1&limit=5"

# 4. Check FastAPI health
echo -e "\n=== FastAPI Health Check ==="
curl http://localhost:8000/api/health

# 5. Ingest data into PostgreSQL
echo -e "\n=== Ingest Data ==="
curl -X POST http://localhost:8000/api/ingest

# 6. Query from FastAPI
echo -e "\n=== FastAPI Customers (Page 1) ==="
curl "http://localhost:8000/api/customers?page=1&limit=5"

# 7. Get specific customer
echo -e "\n=== Get Specific Customer ==="
curl http://localhost:8000/api/customers/CUST001
```

## Technology Stack

### Framework & Libraries

- **Flask**: Mock REST API server
- **FastAPI**: Data ingestion pipeline
- **SQLAlchemy**: ORM for database operations
- **PostgreSQL**: Primary data store
- **Pydantic**: Data validation

### Key Features Implemented

#### Flask Mock Server

✅ Serves customer data from JSON file  
✅ Paginated endpoint with page/limit params  
✅ Single customer retrieval  
✅ Health check endpoint  
✅ 404 error handling  
✅ Response format with metadata

#### FastAPI Pipeline

✅ Data ingestion from Flask with pagination handling  
✅ Upsert logic (update if exists, insert if new)  
✅ SQLAlchemy ORM with proper schema  
✅ Paginated customer queries  
✅ Individual customer lookup  
✅ Error handling and logging

#### Docker Setup

✅ Multi-stage builds for optimization  
✅ Service dependencies and health checks  
✅ Volume persistence for PostgreSQL  
✅ Environment variable configuration  
✅ Proper port mapping

## Database Schema

### Customers Table

```sql
CREATE TABLE customers (
    customer_id VARCHAR(50) PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    phone VARCHAR(20),
    address TEXT,
    date_of_birth DATE,
    account_balance DECIMAL(15, 2),
    created_at TIMESTAMP
);
```

## Data Format

### Customer JSON Structure

```json
{
  "customer_id": "CUST001",
  "first_name": "John",
  "last_name": "Smith",
  "email": "john.smith@email.com",
  "phone": "+1-555-0101",
  "address": "123 Main St, New York, NY 10001",
  "date_of_birth": "1985-03-15",
  "account_balance": 5000.0,
  "created_at": "2023-01-10T08:30:00Z"
}
```

## Troubleshooting

### Services Not Starting

```bash
# Check Docker Compose logs
docker-compose logs

# Restart services
docker-compose restart

# Rebuild images
docker-compose up -d --build
```

### Connection Issues

```bash
# Verify PostgreSQL is healthy
docker exec customer_postgres pg_isready

# Check Flask connectivity
curl http://localhost:5000/api/health

# Check FastAPI connectivity
curl http://localhost:8000/api/health
```

### Database Issues

```bash
# Connect to PostgreSQL directly
docker exec -it customer_postgres psql -U postgres -d customer_db

# Check customers table
SELECT * FROM customers;

# Reset database
docker-compose down
docker volume rm backend-assessment_postgres_data
docker-compose up -d
```

## Stopping Services

### Stop all services

```bash
docker-compose down
```

### Stop and remove data

```bash
docker-compose down -v
```

### Remove everything (containers, volumes, networks)

```bash
docker-compose down -v --rmi all
```

## API Response Formats

### Success Response (Customers List)

```json
{
  "data": [
    {
      "customer_id": "CUST001",
      "first_name": "John",
      "last_name": "Smith",
      "email": "john.smith@email.com",
      "phone": "+1-555-0101",
      "address": "123 Main St, New York, NY 10001",
      "date_of_birth": "1985-03-15",
      "account_balance": 5000.0,
      "created_at": "2023-01-10T08:30:00Z"
    }
  ],
  "total": 21,
  "page": 1,
  "limit": 5
}
```

### Error Response (404)

```json
{
  "detail": "Customer not found"
}
```

### Ingestion Response

```json
{
  "status": "success",
  "records_processed": 21
}
```

## Performance Considerations

1. **Pagination**: Default limit of 10, max 100 records per request
2. **Batch Processing**: FastAPI fetches all data with automatic pagination
3. **Connection Pooling**: SQLAlchemy manages database connections efficiently
4. **Indexes**: Primary key indexed for fast lookups

## Security Notes

- Database credentials stored in `docker-compose.yml` (for dev only)
- In production, use environment variables or secret managers
- Implement authentication/authorization as needed
- Validate all input data before processing

## Validation Checklist

- [ ] All 3 services start successfully with `docker-compose up -d`
- [ ] Flask serves customer data with pagination
- [ ] FastAPI successfully ingests data into PostgreSQL
- [ ] All API endpoints return correct responses
- [ ] Pagination works correctly on all paginated endpoints
- [ ] 404 errors returned for missing customers
- [ ] Upsert logic works (update existing, insert new)
- [ ] Data persists in PostgreSQL across service restarts

## Next Steps

1. Run `docker-compose up -d` to start all services
2. Execute test sequence from "Test Sequence" section
3. Verify all endpoints are working
4. Check database contains 21 customer records
5. Submit for evaluation

---

**Submission:** Ready for backend assessment evaluation.

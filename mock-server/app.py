from flask import Flask, jsonify, request
import json
import os
from pathlib import Path

app = Flask(__name__)

# Load customer data
def load_customers():
    data_path = Path(__file__).parent / "data" / "customers.json"
    with open(data_path, 'r') as f:
        return json.load(f)

CUSTOMERS = load_customers()

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({"status": "healthy"}), 200

@app.route('/api/customers', methods=['GET'])
def get_customers():
    """Paginated list of customers"""
    page = request.args.get('page', default=1, type=int)
    limit = request.args.get('limit', default=10, type=int)
    
    # Validate pagination parameters
    if page < 1 or limit < 1:
        return jsonify({"error": "page and limit must be positive integers"}), 400
    
    # Calculate pagination
    start_idx = (page - 1) * limit
    end_idx = start_idx + limit
    
    paginated_data = CUSTOMERS[start_idx:end_idx]
    
    return jsonify({
        "data": paginated_data,
        "total": len(CUSTOMERS),
        "page": page,
        "limit": limit
    }), 200

@app.route('/api/customers/<customer_id>', methods=['GET'])
def get_customer(customer_id):
    """Get single customer by ID"""
    customer = next((c for c in CUSTOMERS if c['customer_id'] == customer_id), None)
    
    if customer is None:
        return jsonify({"error": "Customer not found"}), 404
    
    return jsonify(customer), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)

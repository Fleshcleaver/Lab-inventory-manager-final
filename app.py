"""
Inventory Management System - Flask REST API
"""
from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime
import json
import os

app = Flask(__name__)
CORS(app)

# In-memory database (use SQLite or PostgreSQL in production)
INVENTORY_FILE = 'inventory.json'
inventory_db = []

def load_inventory():
    """Load inventory from file"""
    global inventory_db
    if os.path.exists(INVENTORY_FILE):
        with open(INVENTORY_FILE, 'r') as f:
            inventory_db = json.load(f)
    else:
        inventory_db = []

def save_inventory():
    """Save inventory to file"""
    with open(INVENTORY_FILE, 'w') as f:
        json.dump(inventory_db, f, indent=2)

def get_next_id():
    """Get next available ID"""
    if not inventory_db:
        return 1
    return max(item['id'] for item in inventory_db) + 1

# Load inventory on startup
load_inventory()


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()}), 200


@app.route('/inventory', methods=['GET'])
def get_inventory():
    """Get all inventory items"""
    # Optional filtering
    category = request.args.get('category')
    min_quantity = request.args.get('min_quantity', type=int)
    
    filtered_inventory = inventory_db
    
    if category:
        filtered_inventory = [item for item in filtered_inventory if item.get('category') == category]
    
    if min_quantity is not None:
        filtered_inventory = [item for item in filtered_inventory if item.get('quantity', 0) >= min_quantity]
    
    return jsonify({
        'items': filtered_inventory,
        'count': len(filtered_inventory)
    }), 200


@app.route('/inventory/<int:item_id>', methods=['GET'])
def get_inventory_item(item_id):
    """Get a specific inventory item by ID"""
    item = next((item for item in inventory_db if item['id'] == item_id), None)
    
    if item is None:
        return jsonify({'error': 'Item not found'}), 404
    
    return jsonify(item), 200


@app.route('/inventory', methods=['POST'])
def create_inventory_item():
    """Create a new inventory item"""
    data = request.get_json()
    
    # Validation
    required_fields = ['name', 'quantity', 'price']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Missing required field: {field}'}), 400
    
    # Create new item
    new_item = {
        'id': get_next_id(),
        'name': data['name'],
        'description': data.get('description', ''),
        'quantity': data['quantity'],
        'price': data['price'],
        'category': data.get('category', 'General'),
        'barcode': data.get('barcode', ''),
        'supplier': data.get('supplier', ''),
        'created_at': datetime.now().isoformat(),
        'updated_at': datetime.now().isoformat()
    }
    
    inventory_db.append(new_item)
    save_inventory()
    
    return jsonify(new_item), 201


@app.route('/inventory/<int:item_id>', methods=['PUT'])
def update_inventory_item(item_id):
    """Update an existing inventory item"""
    item = next((item for item in inventory_db if item['id'] == item_id), None)
    
    if item is None:
        return jsonify({'error': 'Item not found'}), 404
    
    data = request.get_json()
    
    # Update fields
    updateable_fields = ['name', 'description', 'quantity', 'price', 'category', 'barcode', 'supplier']
    for field in updateable_fields:
        if field in data:
            item[field] = data[field]
    
    item['updated_at'] = datetime.now().isoformat()
    save_inventory()
    
    return jsonify(item), 200


@app.route('/inventory/<int:item_id>', methods=['DELETE'])
def delete_inventory_item(item_id):
    """Delete an inventory item"""
    global inventory_db
    
    item = next((item for item in inventory_db if item['id'] == item_id), None)
    
    if item is None:
        return jsonify({'error': 'Item not found'}), 404
    
    inventory_db = [item for item in inventory_db if item['id'] != item_id]
    save_inventory()
    
    return jsonify({'message': 'Item deleted successfully', 'id': item_id}), 200


@app.route('/inventory/search', methods=['GET'])
def search_inventory():
    """Search inventory by name or barcode"""
    query = request.args.get('q', '').lower()
    
    if not query:
        return jsonify({'error': 'Query parameter "q" is required'}), 400
    
    results = [
        item for item in inventory_db
        if query in item.get('name', '').lower() or query in item.get('barcode', '').lower()
    ]
    
    return jsonify({
        'results': results,
        'count': len(results)
    }), 200


@app.route('/inventory/low-stock', methods=['GET'])
def get_low_stock():
    """Get items with low stock"""
    threshold = request.args.get('threshold', default=10, type=int)
    
    low_stock_items = [item for item in inventory_db if item.get('quantity', 0) < threshold]
    
    return jsonify({
        'items': low_stock_items,
        'count': len(low_stock_items),
        'threshold': threshold
    }), 200


# External API integration endpoint
from api_client import fetch_product_by_barcode, fetch_product_by_name

@app.route('/api/external/product/barcode/<barcode>', methods=['GET'])
def get_product_by_barcode(barcode):
    """Fetch product details from OpenFoodFacts by barcode"""
    product_data = fetch_product_by_barcode(barcode)
    
    if product_data is None:
        return jsonify({'error': 'Product not found'}), 404
    
    return jsonify(product_data), 200


@app.route('/api/external/product/search', methods=['GET'])
def search_external_product():
    """Search for products on OpenFoodFacts by name"""
    name = request.args.get('name')
    
    if not name:
        return jsonify({'error': 'Query parameter "name" is required'}), 400
    
    products = fetch_product_by_name(name)
    
    return jsonify({
        'products': products,
        'count': len(products)
    }), 200


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

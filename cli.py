#!/usr/bin/env python3
"""
CLI Interface for Inventory Management System
"""
import argparse
import requests
import json
from typing import Optional
from tabulate import tabulate

API_BASE_URL = "http://localhost:5000"


def make_request(method: str, endpoint: str, data: Optional[dict] = None, params: Optional[dict] = None):
    """Make HTTP request to the API"""
    url = f"{API_BASE_URL}{endpoint}"
    
    try:
        if method == "GET":
            response = requests.get(url, params=params)
        elif method == "POST":
            response = requests.post(url, json=data)
        elif method == "PUT":
            response = requests.put(url, json=data)
        elif method == "DELETE":
            response = requests.delete(url)
        else:
            print(f"Unsupported HTTP method: {method}")
            return None
        
        return response
    except requests.exceptions.ConnectionError:
        print("Error: Cannot connect to the API. Make sure the server is running.")
        return None
    except requests.exceptions.RequestException as e:
        print(f"Error making request: {e}")
        return None


def list_inventory(args):
    """List all inventory items"""
    params = {}
    if args.category:
        params['category'] = args.category
    if args.min_quantity:
        params['min_quantity'] = args.min_quantity
    
    response = make_request("GET", "/inventory", params=params)
    
    if response and response.status_code == 200:
        data = response.json()
        items = data.get('items', [])
        
        if not items:
            print("No inventory items found.")
            return
        
        # Format items for table display
        table_data = []
        for item in items:
            table_data.append([
                item['id'],
                item['name'],
                item.get('category', 'N/A'),
                item['quantity'],
                f"${item['price']:.2f}",
                item.get('barcode', 'N/A')
            ])
        
        headers = ['ID', 'Name', 'Category', 'Quantity', 'Price', 'Barcode']
        print(tabulate(table_data, headers=headers, tablefmt='grid'))
        print(f"\nTotal items: {data.get('count', 0)}")
    else:
        print(f"Error: {response.status_code if response else 'Unknown error'}")


def get_item(args):
    """Get a specific inventory item"""
    response = make_request("GET", f"/inventory/{args.id}")
    
    if response and response.status_code == 200:
        item = response.json()
        print("\n" + "="*50)
        print(f"ID: {item['id']}")
        print(f"Name: {item['name']}")
        print(f"Description: {item.get('description', 'N/A')}")
        print(f"Category: {item.get('category', 'N/A')}")
        print(f"Quantity: {item['quantity']}")
        print(f"Price: ${item['price']:.2f}")
        print(f"Barcode: {item.get('barcode', 'N/A')}")
        print(f"Supplier: {item.get('supplier', 'N/A')}")
        print(f"Created: {item.get('created_at', 'N/A')}")
        print(f"Updated: {item.get('updated_at', 'N/A')}")
        print("="*50 + "\n")
    elif response and response.status_code == 404:
        print(f"Error: Item with ID {args.id} not found.")
    else:
        print(f"Error: {response.status_code if response else 'Unknown error'}")


def add_item(args):
    """Add a new inventory item"""
    data = {
        'name': args.name,
        'quantity': args.quantity,
        'price': args.price
    }
    
    if args.description:
        data['description'] = args.description
    if args.category:
        data['category'] = args.category
    if args.barcode:
        data['barcode'] = args.barcode
    if args.supplier:
        data['supplier'] = args.supplier
    
    response = make_request("POST", "/inventory", data=data)
    
    if response and response.status_code == 201:
        item = response.json()
        print(f"✓ Successfully created item with ID: {item['id']}")
        print(f"  Name: {item['name']}")
        print(f"  Quantity: {item['quantity']}")
        print(f"  Price: ${item['price']:.2f}")
    else:
        print(f"Error: {response.status_code if response else 'Unknown error'}")
        if response:
            print(response.json())


def update_item(args):
    """Update an existing inventory item"""
    data = {}
    
    if args.name:
        data['name'] = args.name
    if args.quantity is not None:
        data['quantity'] = args.quantity
    if args.price is not None:
        data['price'] = args.price
    if args.description:
        data['description'] = args.description
    if args.category:
        data['category'] = args.category
    if args.barcode:
        data['barcode'] = args.barcode
    if args.supplier:
        data['supplier'] = args.supplier
    
    if not data:
        print("Error: No fields to update. Provide at least one field.")
        return
    
    response = make_request("PUT", f"/inventory/{args.id}", data=data)
    
    if response and response.status_code == 200:
        item = response.json()
        print(f"✓ Successfully updated item ID: {item['id']}")
        print(f"  Name: {item['name']}")
        print(f"  Quantity: {item['quantity']}")
        print(f"  Price: ${item['price']:.2f}")
    elif response and response.status_code == 404:
        print(f"Error: Item with ID {args.id} not found.")
    else:
        print(f"Error: {response.status_code if response else 'Unknown error'}")


def delete_item(args):
    """Delete an inventory item"""
    # Confirmation
    if not args.force:
        confirm = input(f"Are you sure you want to delete item ID {args.id}? (y/N): ")
        if confirm.lower() != 'y':
            print("Deletion cancelled.")
            return
    
    response = make_request("DELETE", f"/inventory/{args.id}")
    
    if response and response.status_code == 200:
        print(f"✓ Successfully deleted item ID: {args.id}")
    elif response and response.status_code == 404:
        print(f"Error: Item with ID {args.id} not found.")
    else:
        print(f"Error: {response.status_code if response else 'Unknown error'}")


def search_inventory(args):
    """Search inventory by name or barcode"""
    response = make_request("GET", "/inventory/search", params={'q': args.query})
    
    if response and response.status_code == 200:
        data = response.json()
        items = data.get('results', [])
        
        if not items:
            print(f"No items found matching '{args.query}'")
            return
        
        table_data = []
        for item in items:
            table_data.append([
                item['id'],
                item['name'],
                item.get('category', 'N/A'),
                item['quantity'],
                f"${item['price']:.2f}"
            ])
        
        headers = ['ID', 'Name', 'Category', 'Quantity', 'Price']
        print(tabulate(table_data, headers=headers, tablefmt='grid'))
        print(f"\nFound {data.get('count', 0)} items")
    else:
        print(f"Error: {response.status_code if response else 'Unknown error'}")


def low_stock(args):
    """Show items with low stock"""
    params = {}
    if args.threshold:
        params['threshold'] = args.threshold
    
    response = make_request("GET", "/inventory/low-stock", params=params)
    
    if response and response.status_code == 200:
        data = response.json()
        items = data.get('items', [])
        
        if not items:
            print(f"No items below threshold of {data.get('threshold', 10)}")
            return
        
        table_data = []
        for item in items:
            table_data.append([
                item['id'],
                item['name'],
                item['quantity'],
                f"${item['price']:.2f}"
            ])
        
        headers = ['ID', 'Name', 'Quantity', 'Price']
        print(tabulate(table_data, headers=headers, tablefmt='grid'))
        print(f"\n⚠ {data.get('count', 0)} items below threshold of {data.get('threshold', 10)}")
    else:
        print(f"Error: {response.status_code if response else 'Unknown error'}")


def fetch_product(args):
    """Fetch product details from external API"""
    if args.barcode:
        response = make_request("GET", f"/api/external/product/barcode/{args.barcode}")
    elif args.name:
        response = make_request("GET", "/api/external/product/search", params={'name': args.name})
    else:
        print("Error: Provide either --barcode or --name")
        return
    
    if response and response.status_code == 200:
        if args.barcode:
            # Single product
            product = response.json()
            print("\n" + "="*50)
            print(f"Barcode: {product['barcode']}")
            print(f"Name: {product['name']}")
            print(f"Brand: {product['brand']}")
            print(f"Categories: {product['categories']}")
            print(f"Nutrition Grade: {product['nutrition_grade']}")
            print("="*50 + "\n")
        else:
            # Multiple products
            data = response.json()
            products = data.get('products', [])
            
            if not products:
                print(f"No products found matching '{args.name}'")
                return
            
            table_data = []
            for product in products:
                table_data.append([
                    product['barcode'],
                    product['name'],
                    product['brand'],
                    product['nutrition_grade']
                ])
            
            headers = ['Barcode', 'Name', 'Brand', 'Grade']
            print(tabulate(table_data, headers=headers, tablefmt='grid'))
            print(f"\nFound {data.get('count', 0)} products")
    elif response and response.status_code == 404:
        print("Product not found.")
    else:
        print(f"Error: {response.status_code if response else 'Unknown error'}")


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description='Inventory Management System CLI',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # List command
    list_parser = subparsers.add_parser('list', help='List all inventory items')
    list_parser.add_argument('--category', help='Filter by category')
    list_parser.add_argument('--min-quantity', type=int, help='Filter by minimum quantity')
    list_parser.set_defaults(func=list_inventory)
    
    # Get command
    get_parser = subparsers.add_parser('get', help='Get a specific inventory item')
    get_parser.add_argument('id', type=int, help='Item ID')
    get_parser.set_defaults(func=get_item)
    
    # Add command
    add_parser = subparsers.add_parser('add', help='Add a new inventory item')
    add_parser.add_argument('name', help='Item name')
    add_parser.add_argument('quantity', type=int, help='Item quantity')
    add_parser.add_argument('price', type=float, help='Item price')
    add_parser.add_argument('--description', help='Item description')
    add_parser.add_argument('--category', help='Item category')
    add_parser.add_argument('--barcode', help='Item barcode')
    add_parser.add_argument('--supplier', help='Item supplier')
    add_parser.set_defaults(func=add_item)
    
    # Update command
    update_parser = subparsers.add_parser('update', help='Update an inventory item')
    update_parser.add_argument('id', type=int, help='Item ID')
    update_parser.add_argument('--name', help='New name')
    update_parser.add_argument('--quantity', type=int, help='New quantity')
    update_parser.add_argument('--price', type=float, help='New price')
    update_parser.add_argument('--description', help='New description')
    update_parser.add_argument('--category', help='New category')
    update_parser.add_argument('--barcode', help='New barcode')
    update_parser.add_argument('--supplier', help='New supplier')
    update_parser.set_defaults(func=update_item)
    
    # Delete command
    delete_parser = subparsers.add_parser('delete', help='Delete an inventory item')
    delete_parser.add_argument('id', type=int, help='Item ID')
    delete_parser.add_argument('--force', action='store_true', help='Skip confirmation')
    delete_parser.set_defaults(func=delete_item)
    
    # Search command
    search_parser = subparsers.add_parser('search', help='Search inventory')
    search_parser.add_argument('query', help='Search query (name or barcode)')
    search_parser.set_defaults(func=search_inventory)
    
    # Low stock command
    low_stock_parser = subparsers.add_parser('low-stock', help='Show low stock items')
    low_stock_parser.add_argument('--threshold', type=int, help='Stock threshold (default: 10)')
    low_stock_parser.set_defaults(func=low_stock)
    
    # Fetch external product command
    fetch_parser = subparsers.add_parser('fetch', help='Fetch product from external API')
    fetch_parser.add_argument('--barcode', help='Product barcode')
    fetch_parser.add_argument('--name', help='Product name')
    fetch_parser.set_defaults(func=fetch_product)
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Call the appropriate function
    args.func(args)


if __name__ == '__main__':
    main()

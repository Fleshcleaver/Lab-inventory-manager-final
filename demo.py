#!/usr/bin/env python3
"""
Demo Script - Populate Inventory with Sample Data
"""
import requests
import json
import time

API_URL = "http://localhost:5000"

def check_api():
    """Check if API is running"""
    try:
        response = requests.get(f"{API_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False

def add_item(item):
    """Add an item to inventory"""
    try:
        response = requests.post(f"{API_URL}/inventory", json=item)
        if response.status_code == 201:
            data = response.json()
            print(f"✓ Added: {data['name']} (ID: {data['id']})")
            return True
        else:
            print(f"✗ Failed to add: {item['name']}")
            return False
    except Exception as e:
        print(f"Error: {e}")
        return False

def main():
    print("="*60)
    print("Inventory Management System - Demo Data")
    print("="*60)
    print()
    
    # Check if API is running
    print("Checking API connection...")
    if not check_api():
        print("Error: API is not running. Please start the server first:")
        print("  python app.py")
        return
    
    print("✓ API is running")
    print()
    
    # Sample inventory items
    sample_items = [
        {
            "name": "iPhone 14 Pro",
            "quantity": 25,
            "price": 999.99,
            "description": "Latest iPhone with ProMotion display",
            "category": "Electronics",
            "barcode": "1234567890001",
            "supplier": "Apple Inc."
        },
        {
            "name": "Samsung Galaxy S23",
            "quantity": 30,
            "price": 899.99,
            "description": "Flagship Android smartphone",
            "category": "Electronics",
            "barcode": "1234567890002",
            "supplier": "Samsung"
        },
        {
            "name": "MacBook Air M2",
            "quantity": 15,
            "price": 1199.99,
            "description": "Thin and light laptop with M2 chip",
            "category": "Electronics",
            "barcode": "1234567890003",
            "supplier": "Apple Inc."
        },
        {
            "name": "Sony WH-1000XM5",
            "quantity": 45,
            "price": 399.99,
            "description": "Premium noise-canceling headphones",
            "category": "Audio",
            "barcode": "1234567890004",
            "supplier": "Sony"
        },
        {
            "name": "Dell XPS 15",
            "quantity": 8,
            "price": 1499.99,
            "description": "High-performance laptop for professionals",
            "category": "Electronics",
            "barcode": "1234567890005",
            "supplier": "Dell"
        },
        {
            "name": "Logitech MX Master 3",
            "quantity": 60,
            "price": 99.99,
            "description": "Advanced wireless mouse",
            "category": "Accessories",
            "barcode": "1234567890006",
            "supplier": "Logitech"
        },
        {
            "name": "Kindle Paperwhite",
            "quantity": 40,
            "price": 139.99,
            "description": "Waterproof e-reader with backlight",
            "category": "Electronics",
            "barcode": "1234567890007",
            "supplier": "Amazon"
        },
        {
            "name": "Apple AirPods Pro",
            "quantity": 5,
            "price": 249.99,
            "description": "Wireless earbuds with active noise cancellation",
            "category": "Audio",
            "barcode": "1234567890008",
            "supplier": "Apple Inc."
        },
        {
            "name": "iPad Pro 12.9",
            "quantity": 12,
            "price": 1099.99,
            "description": "Professional tablet with M2 chip",
            "category": "Electronics",
            "barcode": "1234567890009",
            "supplier": "Apple Inc."
        },
        {
            "name": "Mechanical Keyboard RGB",
            "quantity": 35,
            "price": 129.99,
            "description": "Gaming keyboard with Cherry MX switches",
            "category": "Accessories",
            "barcode": "1234567890010",
            "supplier": "Corsair"
        },
        {
            "name": "USB-C Hub",
            "quantity": 80,
            "price": 49.99,
            "description": "7-in-1 USB-C hub with HDMI and card reader",
            "category": "Accessories",
            "barcode": "1234567890011",
            "supplier": "Anker"
        },
        {
            "name": "Portable SSD 1TB",
            "quantity": 3,
            "price": 89.99,
            "description": "Fast external storage drive",
            "category": "Storage",
            "barcode": "1234567890012",
            "supplier": "Samsung"
        },
        {
            "name": "Wireless Charger",
            "quantity": 55,
            "price": 29.99,
            "description": "Fast wireless charging pad",
            "category": "Accessories",
            "barcode": "1234567890013",
            "supplier": "Belkin"
        },
        {
            "name": "4K Monitor 27 inch",
            "quantity": 18,
            "price": 399.99,
            "description": "IPS display with USB-C connectivity",
            "category": "Electronics",
            "barcode": "1234567890014",
            "supplier": "LG"
        },
        {
            "name": "Webcam 1080p",
            "quantity": 42,
            "price": 79.99,
            "description": "Full HD webcam with auto-focus",
            "category": "Accessories",
            "barcode": "1234567890015",
            "supplier": "Logitech"
        }
    ]
    
    print(f"Adding {len(sample_items)} sample items to inventory...")
    print()
    
    success_count = 0
    for item in sample_items:
        if add_item(item):
            success_count += 1
        time.sleep(0.1)  # Small delay to avoid overwhelming the server
    
    print()
    print("="*60)
    print(f"Summary: {success_count}/{len(sample_items)} items added successfully")
    print("="*60)
    print()
    print("Try these CLI commands:")
    print("  python cli.py list")
    print("  python cli.py low-stock --threshold 10")
    print("  python cli.py search 'iPhone'")
    print()

if __name__ == '__main__':
    main()

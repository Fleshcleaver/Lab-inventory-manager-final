# Quick Start Guide

Get started with the Inventory Management System in 5 minutes!

## Installation (2 minutes)

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Running the System (1 minute)

### Step 2: Start the Server

**Linux/Mac:**
```bash
./run.sh
```
or
```bash
python app.py
```

**Windows:**
```cmd
run.bat
```
or
```cmd
python app.py
```

The server will start at `http://localhost:5000`

## Quick Test (2 minutes)

### Step 3: Add Demo Data (Optional)

Open a new terminal and run:

```bash
python demo.py
```

This will populate the inventory with 15 sample items.

### Step 4: Try the CLI

**List all items:**
```bash
python cli.py list
```

**Get low stock items:**
```bash
python cli.py low-stock --threshold 10
```

**Search for items:**
```bash
python cli.py search "iPhone"
```

**Add a new item:**
```bash
python cli.py add "Test Product" 100 9.99 --category General
```

**Get item details:**
```bash
python cli.py get 1
```

**Update an item:**
```bash
python cli.py update 1 --quantity 150
```

## Using the API Directly

### With curl:

**Get all items:**
```bash
curl http://localhost:5000/inventory
```

**Create an item:**
```bash
curl -X POST http://localhost:5000/inventory \
  -H "Content-Type: application/json" \
  -d '{"name": "New Item", "quantity": 50, "price": 29.99}'
```

**Search for products:**
```bash
curl "http://localhost:5000/inventory/search?q=iPhone"
```

### With a Browser:

Open in your browser:
- `http://localhost:5000/health` - Check server health
- `http://localhost:5000/inventory` - View all items
- `http://localhost:5000/api/external/product/barcode/3017620422003` - Fetch Nutella from OpenFoodFacts

## Running Tests

```bash
python test_app.py
```

## Common Commands Cheat Sheet

```bash
# Server
python app.py                              # Start server

# CLI - List & View
python cli.py list                         # List all items
python cli.py list --category Electronics  # Filter by category
python cli.py get 1                        # Get item by ID
python cli.py search "keyword"             # Search items

# CLI - Add & Update
python cli.py add "Name" 100 19.99         # Add item (name, quantity, price)
python cli.py update 1 --quantity 150      # Update item
python cli.py delete 1                     # Delete item

# CLI - Special
python cli.py low-stock --threshold 20     # Show low stock
python cli.py fetch --barcode 3017620422003  # Fetch from OpenFoodFacts

# Testing
python test_app.py                         # Run all tests
```

## Next Steps

1. Check out the full [README.md](README.md) for detailed documentation
2. Explore the API endpoints with Postman or curl
3. Customize the code for your specific needs
4. Add your own features!

## Troubleshooting

**"Cannot connect to API"**
- Make sure the server is running (`python app.py`)
- Check if port 5000 is available

**"Module not found"**
- Install dependencies: `pip install -r requirements.txt`

**Need Help?**
- Read the full [README.md](README.md)
- Check the code comments
- Review the test files for usage examples

---

**You're all set! 🚀**

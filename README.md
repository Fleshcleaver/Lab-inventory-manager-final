# Inventory Management System

A comprehensive inventory management system built with Flask, featuring CRUD operations, external API integration with OpenFoodFacts, a CLI interface, and comprehensive unit tests.

## Features

- **REST API**: Full CRUD operations for inventory management
- **External API Integration**: Fetch product details from OpenFoodFacts by barcode or name
- **CLI Interface**: Command-line tool for easy interaction with the API
- **Unit Tests**: Comprehensive test coverage for all functionality
- **Search & Filter**: Search inventory by name/barcode and filter by category
- **Low Stock Alerts**: Track items below a specified threshold
- **Persistent Storage**: JSON-based storage with automatic persistence

## Project Structure

```
inventory-management/
├── app.py              # Main Flask application with REST API
├── api_client.py       # External API integration (OpenFoodFacts)
├── cli.py              # Command-line interface
├── test_app.py         # Unit tests
├── requirements.txt    # Python dependencies
├── inventory.json      # Persistent inventory storage (auto-generated)
└── README.md          # This file
```

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Setup

1. **Clone or download the project files**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Starting the Flask Server

Run the Flask application:

```bash
python app.py
```

The server will start on `http://localhost:5000`

### API Endpoints

#### Health Check
- **GET** `/health` - Check if the API is running

#### Inventory Operations

- **GET** `/inventory` - Get all inventory items
  - Query params: `category`, `min_quantity`
  
- **GET** `/inventory/<id>` - Get a specific item by ID

- **POST** `/inventory` - Create a new inventory item
  ```json
  {
    "name": "Product Name",
    "quantity": 100,
    "price": 19.99,
    "description": "Optional description",
    "category": "Electronics",
    "barcode": "1234567890",
    "supplier": "Supplier Name"
  }
  ```

- **PUT** `/inventory/<id>` - Update an inventory item
  ```json
  {
    "name": "Updated Name",
    "quantity": 150,
    "price": 24.99
  }
  ```

- **DELETE** `/inventory/<id>` - Delete an inventory item

#### Search & Filter

- **GET** `/inventory/search?q=<query>` - Search by name or barcode

- **GET** `/inventory/low-stock?threshold=<number>` - Get items below threshold

#### External API Integration

- **GET** `/api/external/product/barcode/<barcode>` - Fetch product by barcode from OpenFoodFacts

- **GET** `/api/external/product/search?name=<name>` - Search products on OpenFoodFacts

### Using the CLI

The CLI provides an easy way to interact with the API. Make sure the Flask server is running first.

#### Make CLI executable (Linux/Mac):
```bash
chmod +x cli.py
```

#### Available Commands

**List all items**:
```bash
python cli.py list
python cli.py list --category Electronics
python cli.py list --min-quantity 50
```

**Get a specific item**:
```bash
python cli.py get 1
```

**Add a new item**:
```bash
python cli.py add "iPhone 14" 50 999.99 --description "Latest iPhone" --category Electronics --barcode 1234567890
```

**Update an item**:
```bash
python cli.py update 1 --quantity 75 --price 899.99
```

**Delete an item**:
```bash
python cli.py delete 1
python cli.py delete 1 --force  # Skip confirmation
```

**Search inventory**:
```bash
python cli.py search "iPhone"
```

**Show low stock items**:
```bash
python cli.py low-stock --threshold 20
```

**Fetch product from external API**:
```bash
python cli.py fetch --barcode 3017620422003
python cli.py fetch --name "Nutella"
```

### Running Tests

Run all unit tests:

```bash
python test_app.py
```

Run with verbose output:

```bash
python -m unittest test_app -v
```

Run specific test class:

```bash
python -m unittest test_app.TestInventoryAPI
```

## Example Workflows

### Workflow 1: Adding a Product with External Data

1. Fetch product details from OpenFoodFacts:
   ```bash
   python cli.py fetch --barcode 3017620422003
   ```

2. Use the information to add the product:
   ```bash
   python cli.py add "Nutella" 100 5.99 --category Food --barcode 3017620422003 --supplier Ferrero
   ```

### Workflow 2: Managing Low Stock

1. Check low stock items:
   ```bash
   python cli.py low-stock --threshold 25
   ```

2. Update quantities:
   ```bash
   python cli.py update 1 --quantity 100
   python cli.py update 2 --quantity 150
   ```

### Workflow 3: Using the API with curl

**Create an item**:
```bash
curl -X POST http://localhost:5000/inventory \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Sample Product",
    "quantity": 50,
    "price": 29.99,
    "category": "Electronics"
  }'
```

**Get all items**:
```bash
curl http://localhost:5000/inventory
```

**Search for items**:
```bash
curl "http://localhost:5000/inventory/search?q=Sample"
```

**Fetch external product**:
```bash
curl http://localhost:5000/api/external/product/barcode/3017620422003
```

## API Response Examples

### GET /inventory
```json
{
  "items": [
    {
      "id": 1,
      "name": "iPhone 14",
      "description": "Latest iPhone model",
      "quantity": 50,
      "price": 999.99,
      "category": "Electronics",
      "barcode": "1234567890",
      "supplier": "Apple",
      "created_at": "2024-01-15T10:30:00",
      "updated_at": "2024-01-15T10:30:00"
    }
  ],
  "count": 1
}
```

### GET /api/external/product/barcode/{barcode}
```json
{
  "barcode": "3017620422003",
  "name": "Nutella",
  "brand": "Ferrero",
  "categories": "Spreads",
  "quantity": "750g",
  "nutrition_grade": "e",
  "image_url": "https://..."
}
```

## Testing

The project includes comprehensive unit tests covering:

- All CRUD operations
- Input validation
- Error handling
- External API integration (with mocking)
- Search and filter functionality
- Low stock alerts

### Test Coverage

- **TestInventoryAPI**: Tests for all Flask REST API endpoints
- **TestExternalAPI**: Tests for OpenFoodFacts integration
- **TestExternalAPIEndpoints**: Tests for external API endpoints

## Error Handling

The API returns appropriate HTTP status codes:

- `200 OK` - Successful GET, PUT requests
- `201 Created` - Successful POST request
- `400 Bad Request` - Invalid input
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error

## Data Persistence

Inventory data is automatically saved to `inventory.json` after each modification. The file is created automatically on first run.

## External API - OpenFoodFacts

The system integrates with the OpenFoodFacts API to fetch product information:

- **Product by Barcode**: Fetch complete product details using barcode
- **Product Search**: Search for products by name
- **Data Enrichment**: Use external data to populate inventory items

### Supported Barcodes

OpenFoodFacts supports:
- EAN-13 (most common)
- EAN-8
- UPC-A
- UPC-E

### Example Barcodes to Try

- `3017620422003` - Nutella
- `5449000000996` - Coca-Cola
- `8076809513180` - Barilla Pasta
- `3017620425035` - Kinder Bueno

## Security Considerations

For production use, consider:

- Adding authentication (JWT, OAuth)
- Using a proper database (PostgreSQL, MySQL)
- Adding rate limiting
- Implementing proper error logging
- Using environment variables for configuration
- Adding HTTPS support
- Validating and sanitizing all inputs

## Future Enhancements

Potential improvements:
- User authentication and authorization
- Database integration (SQLite, PostgreSQL)
- Real-time inventory alerts
- Export functionality (CSV, Excel)
- Barcode scanning integration
- Multi-warehouse support
- Purchase order management
- Reporting and analytics
- Web dashboard interface

## Troubleshooting

### CLI Cannot Connect to API
- Ensure the Flask server is running (`python app.py`)
- Check if port 5000 is available
- Verify the API_BASE_URL in cli.py matches your server

### External API Not Working
- Check your internet connection
- OpenFoodFacts may be temporarily unavailable
- Try different products or barcodes

### Tests Failing
- Ensure no Flask server is running during tests
- Delete `inventory.json` if it exists
- Check that all dependencies are installed

## License

This project is created for educational purposes.

## Support

For issues or questions, please check the code comments or create an issue.

---

**Built with Flask, Python, and OpenFoodFacts API**

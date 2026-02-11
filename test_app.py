"""
Unit Tests for Inventory Management System
"""
import unittest
import json
import os
from unittest.mock import patch, MagicMock
from app import app, inventory_db, load_inventory, save_inventory, INVENTORY_FILE
from api_client import fetch_product_by_barcode, fetch_product_by_name, enrich_inventory_item


class TestInventoryAPI(unittest.TestCase):
    """Test cases for the Flask REST API"""
    
    def setUp(self):
        """Set up test client and test data"""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
        
        # Clear inventory database
        global inventory_db
        inventory_db.clear()
        
        # Remove inventory file if it exists
        if os.path.exists(INVENTORY_FILE):
            os.remove(INVENTORY_FILE)
    
    def tearDown(self):
        """Clean up after tests"""
        if os.path.exists(INVENTORY_FILE):
            os.remove(INVENTORY_FILE)
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'healthy')
        self.assertIn('timestamp', data)
    
    def test_get_empty_inventory(self):
        """Test getting empty inventory"""
        response = self.client.get('/inventory')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['count'], 0)
        self.assertEqual(len(data['items']), 0)
    
    def test_create_inventory_item(self):
        """Test creating a new inventory item"""
        item_data = {
            'name': 'Test Product',
            'quantity': 100,
            'price': 19.99,
            'description': 'A test product',
            'category': 'Electronics'
        }
        
        response = self.client.post('/inventory',
                                   data=json.dumps(item_data),
                                   content_type='application/json')
        
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertEqual(data['name'], 'Test Product')
        self.assertEqual(data['quantity'], 100)
        self.assertEqual(data['price'], 19.99)
        self.assertEqual(data['id'], 1)
        self.assertIn('created_at', data)
        self.assertIn('updated_at', data)
    
    def test_create_item_missing_fields(self):
        """Test creating item with missing required fields"""
        item_data = {
            'name': 'Test Product'
            # Missing quantity and price
        }
        
        response = self.client.post('/inventory',
                                   data=json.dumps(item_data),
                                   content_type='application/json')
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('error', data)
    
    def test_get_inventory_with_items(self):
        """Test getting inventory with items"""
        # Create test items
        items = [
            {'name': 'Item 1', 'quantity': 10, 'price': 9.99},
            {'name': 'Item 2', 'quantity': 20, 'price': 19.99}
        ]
        
        for item in items:
            self.client.post('/inventory',
                           data=json.dumps(item),
                           content_type='application/json')
        
        response = self.client.get('/inventory')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['count'], 2)
        self.assertEqual(len(data['items']), 2)
    
    def test_get_specific_item(self):
        """Test getting a specific inventory item"""
        # Create an item
        item_data = {'name': 'Specific Item', 'quantity': 5, 'price': 15.50}
        create_response = self.client.post('/inventory',
                                          data=json.dumps(item_data),
                                          content_type='application/json')
        created_item = json.loads(create_response.data)
        item_id = created_item['id']
        
        # Get the item
        response = self.client.get(f'/inventory/{item_id}')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['name'], 'Specific Item')
        self.assertEqual(data['quantity'], 5)
    
    def test_get_nonexistent_item(self):
        """Test getting an item that doesn't exist"""
        response = self.client.get('/inventory/999')
        self.assertEqual(response.status_code, 404)
        data = json.loads(response.data)
        self.assertIn('error', data)
    
    def test_update_inventory_item(self):
        """Test updating an inventory item"""
        # Create an item
        item_data = {'name': 'Original Name', 'quantity': 10, 'price': 20.00}
        create_response = self.client.post('/inventory',
                                          data=json.dumps(item_data),
                                          content_type='application/json')
        created_item = json.loads(create_response.data)
        item_id = created_item['id']
        
        # Update the item
        update_data = {'name': 'Updated Name', 'quantity': 15}
        response = self.client.put(f'/inventory/{item_id}',
                                   data=json.dumps(update_data),
                                   content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['name'], 'Updated Name')
        self.assertEqual(data['quantity'], 15)
        self.assertEqual(data['price'], 20.00)  # Should remain unchanged
    
    def test_update_nonexistent_item(self):
        """Test updating an item that doesn't exist"""
        update_data = {'name': 'New Name'}
        response = self.client.put('/inventory/999',
                                   data=json.dumps(update_data),
                                   content_type='application/json')
        
        self.assertEqual(response.status_code, 404)
    
    def test_delete_inventory_item(self):
        """Test deleting an inventory item"""
        # Create an item
        item_data = {'name': 'To Delete', 'quantity': 5, 'price': 10.00}
        create_response = self.client.post('/inventory',
                                          data=json.dumps(item_data),
                                          content_type='application/json')
        created_item = json.loads(create_response.data)
        item_id = created_item['id']
        
        # Delete the item
        response = self.client.delete(f'/inventory/{item_id}')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('message', data)
        
        # Verify it's deleted
        get_response = self.client.get(f'/inventory/{item_id}')
        self.assertEqual(get_response.status_code, 404)
    
    def test_delete_nonexistent_item(self):
        """Test deleting an item that doesn't exist"""
        response = self.client.delete('/inventory/999')
        self.assertEqual(response.status_code, 404)
    
    def test_search_inventory(self):
        """Test searching inventory"""
        # Create test items
        items = [
            {'name': 'Apple iPhone', 'quantity': 10, 'price': 999.99},
            {'name': 'Samsung Galaxy', 'quantity': 15, 'price': 899.99},
            {'name': 'Apple iPad', 'quantity': 8, 'price': 599.99}
        ]
        
        for item in items:
            self.client.post('/inventory',
                           data=json.dumps(item),
                           content_type='application/json')
        
        # Search for "Apple"
        response = self.client.get('/inventory/search?q=apple')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['count'], 2)
    
    def test_search_without_query(self):
        """Test search without query parameter"""
        response = self.client.get('/inventory/search')
        self.assertEqual(response.status_code, 400)
    
    def test_low_stock_items(self):
        """Test getting low stock items"""
        # Create test items
        items = [
            {'name': 'Low Stock Item', 'quantity': 5, 'price': 10.00},
            {'name': 'High Stock Item', 'quantity': 100, 'price': 20.00},
            {'name': 'Medium Stock Item', 'quantity': 8, 'price': 15.00}
        ]
        
        for item in items:
            self.client.post('/inventory',
                           data=json.dumps(item),
                           content_type='application/json')
        
        # Get low stock items (threshold=10)
        response = self.client.get('/inventory/low-stock?threshold=10')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['count'], 2)
        self.assertEqual(data['threshold'], 10)
    
    def test_filter_by_category(self):
        """Test filtering inventory by category"""
        # Create test items
        items = [
            {'name': 'Item 1', 'quantity': 10, 'price': 10.00, 'category': 'Electronics'},
            {'name': 'Item 2', 'quantity': 20, 'price': 20.00, 'category': 'Books'},
            {'name': 'Item 3', 'quantity': 15, 'price': 15.00, 'category': 'Electronics'}
        ]
        
        for item in items:
            self.client.post('/inventory',
                           data=json.dumps(item),
                           content_type='application/json')
        
        # Filter by Electronics
        response = self.client.get('/inventory?category=Electronics')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['count'], 2)


class TestExternalAPI(unittest.TestCase):
    """Test cases for external API integration"""
    
    @patch('api_client.requests.get')
    def test_fetch_product_by_barcode_success(self, mock_get):
        """Test successful product fetch by barcode"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'status': 1,
            'product': {
                'product_name': 'Test Product',
                'brands': 'Test Brand',
                'categories': 'Food',
                'quantity': '100g',
                'image_url': 'http://example.com/image.jpg',
                'nutrition_grade_fr': 'a'
            }
        }
        mock_get.return_value = mock_response
        
        result = fetch_product_by_barcode('1234567890')
        
        self.assertIsNotNone(result)
        self.assertEqual(result['name'], 'Test Product')
        self.assertEqual(result['brand'], 'Test Brand')
        self.assertEqual(result['barcode'], '1234567890')
    
    @patch('api_client.requests.get')
    def test_fetch_product_by_barcode_not_found(self, mock_get):
        """Test product not found by barcode"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {'status': 0}
        mock_get.return_value = mock_response
        
        result = fetch_product_by_barcode('0000000000')
        
        self.assertIsNone(result)
    
    @patch('api_client.requests.get')
    def test_fetch_product_by_barcode_error(self, mock_get):
        """Test error handling when fetching by barcode"""
        mock_get.side_effect = Exception("Connection error")
        
        result = fetch_product_by_barcode('1234567890')
        
        self.assertIsNone(result)
    
    @patch('api_client.requests.get')
    def test_fetch_product_by_name_success(self, mock_get):
        """Test successful product search by name"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'products': [
                {
                    'code': '123456',
                    'product_name': 'Product 1',
                    'brands': 'Brand 1',
                    'categories': 'Category 1',
                    'nutrition_grade_fr': 'a'
                },
                {
                    'code': '789012',
                    'product_name': 'Product 2',
                    'brands': 'Brand 2',
                    'categories': 'Category 2',
                    'nutrition_grade_fr': 'b'
                }
            ]
        }
        mock_get.return_value = mock_response
        
        result = fetch_product_by_name('test')
        
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]['name'], 'Product 1')
        self.assertEqual(result[1]['barcode'], '789012')
    
    @patch('api_client.requests.get')
    def test_fetch_product_by_name_empty(self, mock_get):
        """Test search with no results"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {'products': []}
        mock_get.return_value = mock_response
        
        result = fetch_product_by_name('nonexistent')
        
        self.assertEqual(len(result), 0)
    
    @patch('api_client.fetch_product_by_barcode')
    def test_enrich_inventory_item(self, mock_fetch):
        """Test enriching inventory item with external data"""
        mock_fetch.return_value = {
            'barcode': '1234567890',
            'name': 'External Product',
            'brand': 'External Brand',
            'categories': 'Food,Snacks',
            'quantity': '200g'
        }
        
        result = enrich_inventory_item('1234567890')
        
        self.assertIsNotNone(result)
        self.assertEqual(result['name'], 'External Product')
        self.assertEqual(result['barcode'], '1234567890')
        self.assertIn('external_data', result)
    
    @patch('api_client.fetch_product_by_barcode')
    def test_enrich_inventory_item_not_found(self, mock_fetch):
        """Test enriching with non-existent product"""
        mock_fetch.return_value = None
        
        result = enrich_inventory_item('0000000000')
        
        self.assertIsNone(result)


class TestExternalAPIEndpoints(unittest.TestCase):
    """Test cases for external API endpoints in Flask app"""
    
    def setUp(self):
        """Set up test client"""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
    
    @patch('app.fetch_product_by_barcode')
    def test_get_product_by_barcode_endpoint(self, mock_fetch):
        """Test external API barcode endpoint"""
        mock_fetch.return_value = {
            'barcode': '1234567890',
            'name': 'Test Product',
            'brand': 'Test Brand'
        }
        
        response = self.client.get('/api/external/product/barcode/1234567890')
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['name'], 'Test Product')
    
    @patch('app.fetch_product_by_barcode')
    def test_get_product_by_barcode_not_found(self, mock_fetch):
        """Test external API barcode endpoint with not found"""
        mock_fetch.return_value = None
        
        response = self.client.get('/api/external/product/barcode/0000000000')
        
        self.assertEqual(response.status_code, 404)
    
    @patch('app.fetch_product_by_name')
    def test_search_external_product_endpoint(self, mock_fetch):
        """Test external API search endpoint"""
        mock_fetch.return_value = [
            {'barcode': '123', 'name': 'Product 1'},
            {'barcode': '456', 'name': 'Product 2'}
        ]
        
        response = self.client.get('/api/external/product/search?name=test')
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['count'], 2)
    
    def test_search_external_product_no_name(self):
        """Test external API search without name parameter"""
        response = self.client.get('/api/external/product/search')
        
        self.assertEqual(response.status_code, 400)


def run_tests():
    """Run all tests"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestInventoryAPI))
    suite.addTests(loader.loadTestsFromTestCase(TestExternalAPI))
    suite.addTests(loader.loadTestsFromTestCase(TestExternalAPIEndpoints))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result


if __name__ == '__main__':
    result = run_tests()
    exit(0 if result.wasSuccessful() else 1)

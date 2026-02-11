"""
External API Client for OpenFoodFacts
"""
import requests
from typing import Optional, List, Dict

OPENFOODFACTS_API_URL = "https://world.openfoodfacts.org/api/v2"


def fetch_product_by_barcode(barcode: str) -> Optional[Dict]:
    """
    Fetch product details from OpenFoodFacts by barcode
    
    Args:
        barcode: Product barcode (EAN/UPC)
    
    Returns:
        Dictionary with product details or None if not found
    """
    try:
        url = f"{OPENFOODFACTS_API_URL}/product/{barcode}"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            
            if data.get('status') == 1:
                product = data.get('product', {})
                
                return {
                    'barcode': barcode,
                    'name': product.get('product_name', 'Unknown'),
                    'brand': product.get('brands', 'Unknown'),
                    'categories': product.get('categories', ''),
                    'quantity': product.get('quantity', ''),
                    'ingredients': product.get('ingredients_text', ''),
                    'image_url': product.get('image_url', ''),
                    'nutrition_grade': product.get('nutrition_grade_fr', 'unknown'),
                    'countries': product.get('countries', ''),
                    'labels': product.get('labels', '')
                }
        
        return None
    
    except requests.exceptions.RequestException as e:
        print(f"Error fetching product by barcode: {e}")
        return None


def fetch_product_by_name(name: str, page_size: int = 10) -> List[Dict]:
    """
    Search for products on OpenFoodFacts by name
    
    Args:
        name: Product name to search for
        page_size: Number of results to return (default: 10)
    
    Returns:
        List of product dictionaries
    """
    try:
        url = f"{OPENFOODFACTS_API_URL}/search"
        params = {
            'search_terms': name,
            'page_size': page_size,
            'json': 1
        }
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            products = data.get('products', [])
            
            result = []
            for product in products:
                result.append({
                    'barcode': product.get('code', ''),
                    'name': product.get('product_name', 'Unknown'),
                    'brand': product.get('brands', 'Unknown'),
                    'categories': product.get('categories', ''),
                    'image_url': product.get('image_url', ''),
                    'nutrition_grade': product.get('nutrition_grade_fr', 'unknown')
                })
            
            return result
        
        return []
    
    except requests.exceptions.RequestException as e:
        print(f"Error searching products: {e}")
        return []


def enrich_inventory_item(barcode: str) -> Optional[Dict]:
    """
    Enrich an inventory item with external data
    
    Args:
        barcode: Product barcode
    
    Returns:
        Dictionary with enriched product data or None
    """
    product_data = fetch_product_by_barcode(barcode)
    
    if product_data:
        return {
            'name': product_data['name'],
            'description': f"{product_data['brand']} - {product_data.get('quantity', '')}",
            'category': product_data['categories'].split(',')[0] if product_data['categories'] else 'General',
            'barcode': barcode,
            'supplier': product_data['brand'],
            'external_data': product_data
        }
    
    return None

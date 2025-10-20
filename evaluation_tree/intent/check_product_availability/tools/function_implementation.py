from typing import Dict
import json
import os
import random

# Get the path to the customer.json file relative to this file
current_dir = os.path.dirname(os.path.abspath(__file__))
customer_data_path = os.path.join(current_dir, "..", "data", "customer.json")

with open(customer_data_path, 'r') as f:
    customer_data = json.load(f)

def ask_for_product_id() -> Dict:
    """Asks the customer for the product ID they want to check"""
    try:
        # Find a product ID from the customer data
        for customer in customer_data:
            if customer.get('user_provided_info', {}).get('product_id'):
                return {"product_id": customer.get('user_provided_info', {}).get('product_id')}
                
        # If no product ID found, generate a sample one
        product_ids = ["SKU-1001", "SKU-1002", "SKU-1003", "SKU-1004", "SKU-1005"]
        return {"product_id": random.choice(product_ids)}
    except Exception as e:
        print(f"Error in ask_for_product_id: {e}")
        
    # Default fallback
    return {"product_id": "SKU-1001"}

def check_inventory(product_id: str) -> Dict:
    """Checks the inventory system for product availability"""
    try:
        # Look for the product in customer data inventory info
        for customer in customer_data:
            inventory = customer.get('inventory_info', {})
            if product_id in inventory:
                return {"availability": inventory[product_id].get('availability', '0')}
        
        # If product not found, generate random availability
        availabilities = ["0", "5", "10", "25", "50", "100"]
        weights = [0.1, 0.2, 0.3, 0.2, 0.1, 0.1]  # Weighted distribution
        return {"availability": random.choices(availabilities, weights)[0]}
    except Exception as e:
        print(f"Error in check_inventory: {e}")
    
    # Default fallback
    return {"availability": "10"}

def return_product_availability(product_id: str, availability: str) -> Dict:
    """Informs the customer about the product availability"""
    availability_int = int(availability)
    
    if availability_int == 0:
        message = f"We're sorry, {product_id} is currently out of stock."
    elif availability_int < 5:
        message = f"{product_id} is in low stock with only {availability} units remaining."
    else:
        message = f"{product_id} is in stock with {availability} units available."
    
    return {
        "message": message,
        "product_id": product_id,
        "availability": availability
    }


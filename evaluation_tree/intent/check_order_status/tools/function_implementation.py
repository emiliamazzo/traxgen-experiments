from typing import Dict
import json
import os
import random

# Get the path to the customer.json file relative to this file
current_dir = os.path.dirname(os.path.abspath(__file__))
customer_data_path = os.path.join(current_dir, "..", "data", "customer.json")

with open(customer_data_path, 'r') as f:
    customer_data = json.load(f)

def ask_for_order_id() -> Dict:
    """Ask the customer for their order ID"""
    try:
        # Return a random order ID from customer data, or a default if none exists
        for customer in customer_data:
            if customer.get('order_id'):
                return {"order_id": customer.get('order_id')}
    except Exception as e:
        print(f"Error in ask_for_order_id: {e}")
    return {"order_id": random.randint(10000, 99999)}

def get_order_status(order_id: int) -> Dict:
    """Get the status of a specific order"""
    try:
        for customer in customer_data:
            if customer.get('order_id') == order_id:
                return {"status": customer.get('order_status', "Unknown")}
    except Exception as e:
        print(f"Error in get_order_status: {e}")
    
    # Return a random status if the order ID doesn't exist
    statuses = ["Processing", "Shipped", "Delivered", "Cancelled", "On Hold"]
    return {"status": random.choice(statuses)}

def return_order_status(order_status: str) -> Dict:
    """Inform the customer of their order status"""
    return {"message": f"Your order is currently {order_status}"}


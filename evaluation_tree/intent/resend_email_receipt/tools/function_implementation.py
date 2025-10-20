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
    """Asks the customer for their order ID to resend the receipt"""
    try:
        # Return a random order ID from customer data, or a default if none exists
        for customer in customer_data:
            if customer.get('order_id'):
                return {"order_id": customer.get('order_id')}
    except Exception as e:
        print(f"Error in ask_for_order_id: {e}")
    
    # Default fallback
    return {"order_id": random.randint(10000, 99999)}

def check_order_exists(order_id: int) -> Dict:
    """Verifies if the order ID exists in the system"""
    try:
        # Check if the order exists in customer data
        for customer in customer_data:
            if customer.get('order_id') == order_id:
                return {"exists": True, "order_id": order_id}
    except Exception as e:
        print(f"Error in check_order_exists: {e}")
    
    # Random generation for simulation purposes
    exists = random.choices([True, False], weights=[0.7, 0.3])[0]
    return {"exists": exists, "order_id": order_id}

def send_email_receipt(order_id: int) -> Dict:
    """Resends the email receipt for a valid order"""
    # Find the order if it exists
    try:
        for customer in customer_data:
            if customer.get('order_id') == order_id:
                return {
                    "status": "Email Sent",
                    "order_id": order_id,
                    "message": f"Receipt for order #{order_id} has been resent to your email address."
                }
    except Exception as e:
        print(f"Error in send_email_receipt: {e}")
    
    # Default response
    return {
        "status": "Email Sent",
        "order_id": order_id,
        "message": f"Receipt for order #{order_id} has been resent to your email address."
    }

def escalate_to_support(order_id: int) -> Dict:
    """Escalates the issue to support team when the order cannot be found"""
    return {
        "status": "Escalated",
        "order_id": order_id,
        "ticket_id": random.randint(100000, 999999),
        "message": f"We could not locate order #{order_id}. Your request has been escalated to our support team."
    }


from typing import Dict, Optional
import json
import os
import random
from datetime import datetime, timedelta

# # Load employee data
current_dir = os.path.dirname(os.path.abspath(__file__))
# employee_data_path = os.path.join(current_dir, "..", "data", "employee.json")

# with open(employee_data_path, 'r') as f:
#     employee_data = json.load(f)

# Get the path to the customer.json file relative to this file
customer_data_path = os.path.join(current_dir, "..", "data", "customer.json")

with open(customer_data_path, 'r') as f:
    customer_data = json.load(f)

def ask_suspension_type() -> Dict:
    """Asks the user for the type of suspension (temporary or permanent)"""
    # For demonstration purposes, randomly return temporary or permanent
    suspension_types = ["temporary", "permanent"]
    return {"suspension_type": random.choice(suspension_types)}

def ask_suspension_reason() -> Dict:
    """Asks the user for the reason behind the suspension request"""
    # Common suspension reasons
    reasons = [
        "Leave of Absence", 
        "Policy Violation", 
        "Security Concern",
        "Account Compromise",
        "Extended Vacation"
    ]
    return {"reason": random.choice(reasons)}

def get_user_status(customer_id: int) -> Dict:
    """Retrieves the current suspension status of the user"""
    try:
        for employee in customer_data:
            if employee.get('customer_id') == customer_id:
                suspension = employee.get('suspension', {})
                return {"suspension": suspension}
    except Exception as e:
        print(f"Error in get_user_status: {e}")
    
    # Default response with random suspension status
    suspension_status = random.choice(["suspended", "not suspended"])
    return {
        "suspension": {
            "suspension_id": random.randint(100000, 999999),
            "suspension_status": suspension_status
        }
    }

def notify_already_suspended(customer_id: int) -> Dict:
    """Informs the user that their account is already suspended"""
    return {
        "message": "Your account is already suspended. No further action is required.",
        "status": "Notification Sent"
    }

def ask_reactivation_date() -> Dict:
    """Asks the user for the date when they want their account reactivated (for temporary suspensions only)"""
    # Generate a random future date within 30 days
    today = datetime.now()
    future_date = today + timedelta(days=random.randint(1, 30))
    formatted_date = future_date.strftime("%Y-%m-%d")
    
    return {"reactivation_date": formatted_date}

def suspend_account(customer_id: int, type: str, reason: str, reactivation_date: Optional[str] = None) -> Dict:
    """Suspends the user's account with the provided parameters"""
    response = {
        "suspension_id": random.randint(100000, 999999),
        "status": "Account Suspended",
        "type": type,
        "reason": reason
    }
    
    if reactivation_date:
        response["reactivation_date"] = reactivation_date
        response["message"] = f"Account has been temporarily suspended until {reactivation_date}."
    else:
        response["message"] = "Account has been permanently suspended."
    
    return response

def send_suspension_confirmation(customer_id: int) -> Dict:
    """Sends a confirmation message about the suspension to the user"""
    return {
        "status": "Confirmation Sent",
        "message": "A confirmation regarding your account suspension has been sent to your registered email address."
    }

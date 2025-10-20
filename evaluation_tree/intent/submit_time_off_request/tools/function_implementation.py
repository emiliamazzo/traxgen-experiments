from typing import Dict
import json
import os
import random
from datetime import datetime, timedelta

# Load customer data
current_dir = os.path.dirname(os.path.abspath(__file__))
customer_data_path = os.path.join(current_dir, "..", "data", "customer.json")

with open(customer_data_path, 'r') as f:
    customer_data = json.load(f)

def ask_for_pto_dates() -> Dict:
    """Ask the employee for their requested time off start and end dates"""
    try:
        for customer in customer_data:
            provided_info = customer.get('user_provided_info', {})
            if provided_info.get('start_date') and provided_info.get('end_date'):
                return {
                    "start_date": provided_info.get('start_date'),
                    "end_date": provided_info.get('end_date')
                }
    except Exception as e:
        print(f"Error in ask_for_pto_dates: {e}")
    
    # Generate random dates if not found in data
    today = datetime.now()
    start_date = (today + timedelta(days=random.randint(7, 30))).strftime("%Y-%m-%d")
    end_date = (today + timedelta(days=random.randint(31, 45))).strftime("%Y-%m-%d")
    return {"start_date": start_date, "end_date": end_date}

def get_pto_balance(customer_id: int) -> Dict:
    """Retrieve the employee's current PTO balance"""
    try:
        for customer in customer_data:
            if customer.get('customer_id') == customer_id:
                vacation_info = customer.get('vacation', {})
                return {"pto_balance": vacation_info.get('pto_balance', random.randint(0, 20))}
    except Exception as e:
        print(f"Error in get_pto_balance: {e}")
    
    return {"pto_balance": random.randint(0, 20)}

def inform_employee_balance_low() -> Dict:
    """Inform the employee that their PTO balance is too low"""
    return {"message": "Your PTO balance is insufficient for the requested time off."}

def check_conflicts(start_date: str, end_date: str, pto_balance: float) -> Dict:
    """Check for scheduling conflicts with the requested time off dates"""
    try:
        for customer in customer_data:
            vacation_info = customer.get('vacation', {})
            if vacation_info.get('has_conflict') is not None:
                return {"conflict_status": vacation_info.get('has_conflict', False)}
    except Exception as e:
        print(f"Error in check_conflicts: {e}")
    
    # Random conflict determination if not found in data
    return {"conflict_status": random.choices([True, False], weights=[20, 80])[0]}

def inform_employee_conflict() -> Dict:
    """Inform the employee about scheduling conflicts"""
    return {"message": "There is a scheduling conflict with your requested time off dates."}

def submit_leave_request(customer_id: int, start_date: str, end_date: str) -> Dict:
    """Submit the leave request for the specified dates"""
    try:
        for customer in customer_data:
            if customer.get('customer_id') == customer_id:
                vacation_info = customer.get('vacation', {})
                if vacation_info.get('leave_request_id'):
                    return {"leave_request_id": vacation_info.get('leave_request_id')}
    except Exception as e:
        print(f"Error in submit_leave_request: {e}")
    
    return {"leave_request_id": random.randint(100000, 999999)}

def notify_manager(manager_id: int, leave_request_id: int) -> Dict:
    """Notify the employee's manager of the submitted leave request"""
    return {
        "manager_notification_status": "Sent",
        "manager_id": manager_id,
        "request_id": leave_request_id
    }

def send_confirmation(customer_id: int, leave_request_id: int) -> Dict:
    """Send a confirmation of the leave request to the employee"""
    return {
        "confirmation_status": "Sent",
        "customer_id": customer_id,
        "request_id": leave_request_id,
        "message": f"Your time off request (ID: {leave_request_id}) has been submitted successfully."
    } 
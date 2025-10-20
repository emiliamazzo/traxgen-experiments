from typing import Dict
import json
import os
import random
import re

# Get the path to the customer.json file relative to this file
current_dir = os.path.dirname(os.path.abspath(__file__))
customer_data_path = os.path.join(current_dir, "..", "data", "customer.json")

with open(customer_data_path, 'r') as f:
    customer_data = json.load(f)

def get_employment_details(customer_id: int) -> Dict:
    """Retrieves employee's employment type and status"""
    try:
        for employee in customer_data:
            if employee.get('customer_id') == customer_id:
                return {
                    "employment_type": employee.get('employment_type', "Full Time"),
                    "employee_status": "Active"
                }
    except Exception as e:
        print(f"Error in get_employment_details: {e}")
    
    # Default values if not found
    return {
        "employment_type": "Full Time",
        "employee_status": "Active"
    }

def validate_address(address: str) -> Dict:
    """Validates whether the provided address is correctly formatted and exists"""
    try:
        # Simple validation: should have street number, street name, city, state/country and zip/postal code
        # This is a simplified validation for demonstration
        pattern = r'^\d+\s+[\w\s]+,\s+[\w\s]+,\s+[\w\s]+(\s+\d+)?$'
        is_valid = bool(re.match(pattern, address))
        
        # For demonstration purposes, also randomly return invalid sometimes
        validation_states = ["valid", "invalid"]
        weights = [0.8, 0.2]  # 80% valid, 20% invalid
        validation_status = random.choices(validation_states, weights)[0]
        
        return {"validation_status": validation_status}
    except Exception as e:
        print(f"Error in validate_address: {e}")
    
    return {"validation_status": "valid"}

def escalate_to_hr(customer_id: int) -> Dict:
    """Escalates the address update request to HR for manual review"""
    return {
        "escalation_id": random.randint(1000, 9999),
        "status": "Escalated",
        "message": "Address validation failed. Request escalated to HR."
    }

def update_employee_address(customer_id: int, address: str) -> Dict:
    """Updates the employee's address in the system"""
    return {
        "update_status": "Success",
        "message": f"Address updated successfully to: {address}"
    }

def notify_payroll(customer_id: int) -> Dict:
    """Notifies the payroll department about the address change"""
    return {
        "notification_status": "Sent",
        "message": "Payroll department has been notified of the address change."
    }

def check_contact_info(customer_id: int) -> Dict:
    """Checks if the employee has contact information in the system"""
    try:
        for employee in customer_data:
            if employee.get('customer_id') == customer_id:
                return {"has_contact_info": employee.get('has_contact_info', False)}
    except Exception as e:
        print(f"Error in check_contact_info: {e}")
    
    # Default to a random value if not found
    return {"has_contact_info": random.choice([True, False])}

def update_contact_info(customer_id: int, new_phone: int) -> Dict:
    """Updates the employee's phone number in the system"""
    return {
        "phone_update_status": "Success",
        "message": f"Phone number updated to: {new_phone}"
    }


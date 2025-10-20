update_address_functions = [
    {
        "name": "get_employment_details",
        "description": "Retrieves employee's employment type and status",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "ID of the employee"}
            },
            "required": ["customer_id"]
        }
    },
    {
        "name": "validate_address",
        "description": "Validates whether the provided address is correctly formatted and exists",
        "parameters": {
            "type": "object",
            "properties": {
                "address": {"type": "string", "description": "Address to validate"}
            },
            "required": ["address"]
        }
    },
    {
        "name": "escalate_to_hr",
        "description": "Escalates the address update request to HR for manual review",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "ID of the employee"}
            },
            "required": ["customer_id"]
        }
    },
    {
        "name": "update_employee_address",
        "description": "Updates the employee's address in the system",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "ID of the employee"},
                "address": {"type": "string", "description": "New address to update in the system"}
            },
            "required": ["customer_id", "address"]
        }
    },
    {
        "name": "notify_payroll",
        "description": "Notifies the payroll department about the address change",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "ID of the employee"}
            },
            "required": ["customer_id"]
        }
    },
    {
        "name": "check_contact_info",
        "description": "Checks if the employee has contact information in the system",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "ID of the employee"}
            },
            "required": ["customer_id"]
        }
    },
    {
        "name": "update_contact_info",
        "description": "Updates the employee's phone number in the system",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "ID of the employee"},
                "new_phone": {"type": "integer", "description": "New phone number to update in the system"}
            },
            "required": ["customer_id", "new_phone"]
        }
    }
] 
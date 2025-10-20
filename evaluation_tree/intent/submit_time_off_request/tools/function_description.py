submit_time_off_request_functions = [
    {
        "name": "ask_for_pto_dates",
        "description": "Asks the employee for their requested time off start and end dates",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "get_pto_balance",
        "description": "Retrieves the employee's current PTO (Paid Time Off) balance",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "ID of the employee requesting time off"}
            },
            "required": ["customer_id"]
        }
    },
    {
        "name": "inform_employee_balance_low",
        "description": "Informs the employee that their PTO balance is too low for the requested time off",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "check_conflicts",
        "description": "Checks for scheduling conflicts with the requested time off dates",
        "parameters": {
            "type": "object",
            "properties": {
                "start_date": {"type": "string", "description": "Start date for the requested time off (YYYY-MM-DD format)"},
                "end_date": {"type": "string", "description": "End date for the requested time off (YYYY-MM-DD format)"},
                "pto_balance": {"type": "number", "description": "Employee's current PTO balance in days"}
            },
            "required": ["start_date", "end_date", "pto_balance"]
        }
    },
    {
        "name": "inform_employee_conflict",
        "description": "Informs the employee that there's a scheduling conflict with their requested dates",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "submit_leave_request",
        "description": "Submits the leave request for the specified dates",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "ID of the employee requesting time off"},
                "start_date": {"type": "string", "description": "Start date for the requested time off (YYYY-MM-DD format)"},
                "end_date": {"type": "string", "description": "End date for the requested time off (YYYY-MM-DD format)"}
            },
            "required": ["customer_id", "start_date", "end_date"]
        }
    },
    {
        "name": "notify_manager",
        "description": "Notifies the employee's manager of the submitted leave request",
        "parameters": {
            "type": "object",
            "properties": {
                "manager_id": {"type": "integer", "description": "ID of the employee's manager"},
                "leave_request_id": {"type": "integer", "description": "ID of the submitted leave request"}
            },
            "required": ["manager_id", "leave_request_id"]
        }
    },
    {
        "name": "send_confirmation",
        "description": "Sends a confirmation of the leave request to the employee",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "ID of the employee requesting time off"},
                "leave_request_id": {"type": "integer", "description": "ID of the submitted leave request"}
            },
            "required": ["customer_id", "leave_request_id"]
        }
    }
] 
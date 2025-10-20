account_suspension_request_functions = [
    {
        "name": "ask_suspension_type",
        "description": "Asks the user for the type of suspension (temporary or permanent)",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "ask_suspension_reason",
        "description": "Asks the user for the reason behind the suspension request",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "get_user_status",
        "description": "Retrieves the current suspension status of the user",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "ID of the employee"}
            },
            "required": ["customer_id"]
        }
    },
    {
        "name": "notify_already_suspended",
        "description": "Informs the user that their account is already suspended",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "ID of the employee"}
            },
            "required": ["customer_id"]
        }
    },
    {
        "name": "ask_reactivation_date",
        "description": "Asks the user for the date when they want their account reactivated (for temporary suspensions only)",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "suspend_account",
        "description": "Suspends the user's account with the provided parameters",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "ID of the employee"},
                "type": {"type": "string", "description": "Type of suspension (temporary or permanent)"},
                "reason": {"type": "string", "description": "Reason for suspension"},
                "reactivation_date": {"type": "string", "description": "Date for account reactivation (optional)"}
            },
            "required": ["customer_id", "type", "reason"]
        }
    },
    {
        "name": "send_suspension_confirmation",
        "description": "Sends a confirmation message about the suspension to the user",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "ID of the employee"}
            },
            "required": ["customer_id"]
        }
    }
]

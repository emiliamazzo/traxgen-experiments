resend_email_receipt_functions = [
    {
        "name": "ask_for_order_id",
        "description": "Asks the customer for their order ID to resend the receipt",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "check_order_exists",
        "description": "Verifies if the order ID exists in the system",
        "parameters": {
            "type": "object",
            "properties": {
                "order_id": {"type": "integer", "description": "ID of the order to check"}
            },
            "required": ["order_id"]
        }
    },
    {
        "name": "send_email_receipt",
        "description": "Resends the email receipt for a valid order",
        "parameters": {
            "type": "object",
            "properties": {
                "order_id": {"type": "integer", "description": "ID of the order for which to resend the receipt"}
            },
            "required": ["order_id"]
        }
    },
    {
        "name": "escalate_to_support",
        "description": "Escalates the issue to support team when the order cannot be found",
        "parameters": {
            "type": "object",
            "properties": {
                "order_id": {"type": "integer", "description": "ID of the order that could not be found"}
            },
            "required": ["order_id"]
        }
    }
] 
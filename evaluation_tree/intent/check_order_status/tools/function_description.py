check_order_status_functions = [
    {
        "name": "ask_for_order_id",
        "description": "Asks the customer for their order ID",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "get_order_status",
        "description": "Retrieves the status of a specific order",
        "parameters": {
            "type": "object",
            "properties": {
                "order_id": {"type": "integer", "description": "ID of the order to check"}
            },
            "required": ["order_id"]
        }
    },
    {
        "name": "return_order_status",
        "description": "Informs the customer of their order status",
        "parameters": {
            "type": "object",
            "properties": {
                "order_status": {"type": "string", "description": "Status of the order"}
            },
            "required": ["order_status"]
        }
    }
] 
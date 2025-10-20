check_product_availability_functions = [
    {
        "name": "ask_for_product_id",
        "description": "Asks the customer for the product ID they want to check",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "check_inventory",
        "description": "Checks the inventory system for product availability",
        "parameters": {
            "type": "object",
            "properties": {
                "product_id": {"type": "string", "description": "ID of the product to check"}
            },
            "required": ["product_id"]
        }
    },
    {
        "name": "return_product_availability",
        "description": "Informs the customer about the product availability",
        "parameters": {
            "type": "object",
            "properties": {
                "product_id": {"type": "string", "description": "ID of the product checked"},
                "availability": {"type": "string", "description": "Availability status of the product"}
            },
            "required": ["product_id", "availability"]
        }
    }
] 
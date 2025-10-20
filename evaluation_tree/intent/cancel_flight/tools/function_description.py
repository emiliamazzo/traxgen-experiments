cancel_flight_functions = [
    {
        "name": "get_customer_loyalty_info",
        "description": "Retrieves the customer's loyalty info including frequent flyer status and loyalty points",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "Customer's unique ID"}
            },
            "required": ["customer_id"]
        }
    },
    {
        "name": "get_booking_details",
        "description": "Retrieves details of the customer's existing booking",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "Customer's unique ID"}
            },
            "required": ["customer_id"]
        }
    },
    {
        "name": "check_cancellation_policy",
        "description": "Checks if the booking is refundable",
        "parameters": {
            "type": "object",
            "properties": {
                "booking_id": {"type": "integer", "description": "Booking ID to check refund policy"}
            },
            "required": ["booking_id"]
        }
    },
    {
        "name": "calculate_cancellation_fee",
        "description": "Calculates applicable cancellation fee for the booking",
        "parameters": {
            "type": "object",
            "properties": {
                "booking_id": {"type": "integer", "description": "Booking ID for fee calculation"}
            },
            "required": ["booking_id"]
        }
    },
    {
        "name": "waive_cancellation_fee",
        "description": "Attempts to waive the cancellation fee based on loyalty points",
        "parameters": {
            "type": "object",
            "properties": {
                "loyalty_points": {"type": "integer", "description": "Loyalty points of the customer"},
                "booking_id": {"type": "integer", "description": "Booking ID"}
            },
            "required": ["loyalty_points", "booking_id"]
        }
    },
    {
        "name": "offer_alternate_flight_options",
        "description": "Provides alternate flight options for the customer",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "Customer ID"},
                "original_booking_id": {"type": "integer", "description": "Original booking ID"}
            },
            "required": ["customer_id", "original_booking_id"]
        }
    },
    {
        "name": "process_flight_change",
        "description": "Processes change to a new flight booking",
        "parameters": {
            "type": "object",
            "properties": {
                "old_booking_id": {"type": "integer", "description": "Old booking ID"}
            },
            "required": ["old_booking_id"]
        }
    },
    {
        "name": "cancel_flight",
        "description": "Cancels the flight booking",
        "parameters": {
            "type": "object",
            "properties": {
                "booking_id": {"type": "integer", "description": "Booking ID to cancel"}
            },
            "required": ["booking_id"]
        }
    },
    {
        "name": "get_customer_payment_method",
        "description": "Gets payment method used in a specific booking",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "Customer ID"},
                "booking_id": {"type": "integer", "description": "Booking ID"}
            },
            "required": ["customer_id", "booking_id"]
        }
    },
    {
        "name": "process_refund",
        "description": "Processes refund back to the customer",
        "parameters": {
            "type": "object",
            "properties": {
                "booking_id": {"type": "integer", "description": "Booking ID for refund"},
                "payment_method": {"type": "string", "description": "Original payment method used"}
            },
            "required": ["booking_id", "payment_method"]
        }
    },
    {
        "name": "issue_travel_credit",
        "description": "Issues a travel credit instead of a refund",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "Customer ID"},
                "amount": {"type": "number", "description": "Amount to be credited"}
            },
            "required": ["customer_id", "amount"]
        }
    }
]

flight_disruption_functions = [
    {
        "name": "get_booking_details",
        "description": "Retrieves booking information including booking ID, origin, and destination",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "Customer ID"}
            },
            "required": ["customer_id"]
        }
    },
    {
        "name": "check_flight_status",
        "description": "Checks the current flight status including delay reason and duration",
        "parameters": {
            "type": "object",
            "properties": {
                "flight_number": {"type": "integer", "description": "Flight number"},
                "flight_date": {"type": "string", "description": "Date of the flight"}
            },
            "required": ["flight_number", "flight_date"]
        }
    },
    {
        "name": "notify_customer_disruption",
        "description": "Notifies the customer of the disruption with relevant details",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "Customer ID"},
                "flight_number": {"type": "integer", "description": "Flight number"},
                "status": {"type": "string", "description": "Flight status"},
                "delay_reason": {"type": "string", "description": "Reason for delay"},
                "estimated_delay_minutes": {"type": "integer", "description": "Estimated delay in minutes"}
            },
            "required": ["customer_id", "flight_number", "status"]
        }
    },
    {
        "name": "ask_rebooking_preference",
        "description": "Asks the customer if they want to rebook",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "Customer ID"}
            },
            "required": ["customer_id"]
        }
    },
    {
        "name": "search_alternate_flights",
        "description": "Searches for alternate flights for the disrupted route",
        "parameters": {
            "type": "object",
            "properties": {
                "origin": {"type": "string", "description": "Origin airport"},
                "destination": {"type": "string", "description": "Destination airport"},
                "flight_date": {"type": "string", "description": "Flight date"},
                "cabin_class": {"type": "string", "description": "Preferred cabin class"}
            },
            "required": ["origin", "destination", "flight_date", "cabin_class"]
        }
    },
    {
        "name": "offer_flight_options_to_customer",
        "description": "Presents alternate flights and collects the customer's selected option",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "Customer ID"},
                "flights": {"type": "array", "items": {"type": "integer"}, "description": "List of alternate flight IDs"}
            },
            "required": ["customer_id", "flights"]
        }
    },
    {
        "name": "create_rebooking",
        "description": "Creates a new booking with the selected alternate flight",
        "parameters": {
            "type": "object",
            "properties": {
                "original_booking_id": {"type": "integer", "description": "Original booking ID"},
                "new_flight_id": {"type": "integer", "description": "New flight ID selected by customer"}
            },
            "required": ["original_booking_id", "new_flight_id"]
        }
    },
    {
        "name": "process_fare_difference",
        "description": "Processes the fare difference for the rebooked flight",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "Customer ID"},
                "fare_difference": {"type": "number", "description": "Fare difference amount"}
            },
            "required": ["customer_id", "fare_difference"]
        }
    },
    {
        "name": "check_overnight_need",
        "description": "Checks if overnight accommodation is required based on delay",
        "parameters": {
            "type": "object",
            "properties": {
                "estimated_delay_minutes": {"type": "integer", "description": "Estimated delay in minutes"}
            },
            "required": ["estimated_delay_minutes"]
        }
    },
    {
        "name": "arrange_accommodation",
        "description": "Arranges hotel accommodation for the customer",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "Customer ID"}
            },
            "required": ["customer_id"]
        }
    },
    {
        "name": "arrange_transport",
        "description": "Arranges transport to hotel accommodation",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "Customer ID"},
                "hotel_booking_id": {"type": "integer", "description": "Hotel booking ID"}
            },
            "required": ["customer_id", "hotel_booking_id"]
        }
    },
    {
        "name": "issue_meal_vouchers",
        "description": "Issues meal vouchers based on flight delay duration",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "Customer ID"},
                "delay": {"type": "integer", "description": "Delay in minutes"}
            },
            "required": ["customer_id", "delay"]
        }
    },
    {
        "name": "offer_compensation",
        "description": "Offers compensation to customers impacted by the disruption",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "Customer ID"},
                "delay_reason": {"type": "string", "description": "Reason for the delay"},
                "extra_miles": {"type": "integer", "description": "Additional loyalty miles awarded", "default": 0}
            },
            "required": ["customer_id", "delay_reason"]
        }
    }
]

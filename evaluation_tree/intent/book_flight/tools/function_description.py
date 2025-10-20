book_flight_functions = [
    {
        "name": "ask_for_basic_flight_details",
        "description": "Collects basic flight details such as origin, destination, and travel dates",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "get_customer_preferences",
        "description": "Retrieves customer's cabin and seat preferences",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "ID of the customer"}
            },
            "required": ["customer_id"]
        }
    },
    {
        "name": "get_customer_frequent_traveler_status",
        "description": "Retrieves the customer's frequent traveler status",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "ID of the customer"}
            },
            "required": ["customer_id"]
        }
    },
    {
        "name": "search_regular_flights",
        "description": "Searches for available regular flights",
        "parameters": {
            "type": "object",
            "properties": {
                "origin": {"type": "string", "description": "Origin airport code"},
                "destination": {"type": "string", "description": "Destination airport code"},
                "departure_date": {"type": "string", "description": "Date of departure"},
                "return_date": {"type": "string", "description": "Date of return"},
                "cabin_preference": {"type": "string", "description": "Preferred cabin class"},
                "seat_preference": {"type": "string", "description": "Preferred seat choice"}
            },
            "required": ["origin", "destination", "departure_date", "return_date"]
        }
    },
    {
        "name": "search_priority_flights",
        "description": "Searches for available priority flights for high-status members",
        "parameters": {
            "type": "object",
            "properties": {
                "origin": {"type": "string", "description": "Origin airport code"},
                "destination": {"type": "string", "description": "Destination airport code"},
                "departure_date": {"type": "string", "description": "Date of departure"},
                "return_date": {"type": "string", "description": "Date of return"},
                "cabin_preference": {"type": "string", "description": "Preferred cabin class"},
                "seat_preference": {"type": "string", "description": "Preferred seat choice"}
            },
            "required": ["origin", "destination", "departure_date", "return_date"]
        }
    },
    {
        "name": "get_passport_visa_info",
        "description": "Retrieves customer's passport and visa information",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "ID of the customer"}
            },
            "required": ["customer_id"]
        }
    },
    {
        "name": "check_visa_requirements",
        "description": "Checks visa requirements based on customer ID and destination",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "ID of the customer"},
                "destination": {"type": "string", "description": "Destination airport code"}
            },
            "required": ["customer_id", "destination"]
        }
    },
    {
        "name": "get_customer_payment_method",
        "description": "Retrieves the payment method used by the customer",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "ID of the customer"}
            },
            "required": ["customer_id"]
        }
    },
    {
        "name": "create_booking",
        "description": "Creates a booking using standard payment",
        "parameters": {
            "type": "object",
            "properties": {
                "flight_number": {"type": "integer", "description": "Flight number to book"}
            },
            "required": ["flight_number"]
        }
    },
    {
        "name": "create_booking_with_points",
        "description": "Creates a booking using loyalty points",
        "parameters": {
            "type": "object",
            "properties": {
                "flight_number": {"type": "integer", "description": "Flight number to book with points"}
            },
            "required": ["flight_number"]
        }
    },
    {
        "name": "add_special_services",
        "description": "Adds requested special assistance services to the booking",
        "parameters": {
            "type": "object",
            "properties": {
                "booking_id": {"type": "integer", "description": "ID of the booking"},
                "service_type": {"type": "string", "description": "Type of special assistance"}
            },
            "required": ["booking_id", "service_type"]
        }
    },
    {
        "name": "notify_airport_ground_team",
        "description": "Notifies the ground staff for special assistance services",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "ID of the customer"},
                "booking_id": {"type": "integer", "description": "ID of the booking"},
                "service_type": {"type": "string", "description": "Type of special assistance"}
            },
            "required": ["customer_id", "booking_id", "service_type"]
        }
    }
]


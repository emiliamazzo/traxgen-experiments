from typing import Dict
import json
import os
import random

# Get the path to the customer.json file relative to this file
current_dir = os.path.dirname(os.path.abspath(__file__))
customer_data_path = os.path.join(current_dir, "..", "data", "customer.json")

with open(customer_data_path, 'r') as f:
    customer_data = json.load(f)


# Client Information Tools
def ask_for_basic_flight_details() -> Dict:
    return {
        "origin": "SEA",
        "destination": "EZE",
        "departure_date": "2025-06-17",
        "return_date": "2025-08-07"
    }

def get_customer_preferences(customer_id: int) -> Dict:
    try:
        for customer in customer_data:
            if customer.get('customer_id') == customer_id:
                info = customer.get('user_provided_info', {})
                return {
                    "cabin_preference": info.get("cabin_preference", "Economy"),
                    "seat_preference": info.get("seat_preference", "Aisle")
                }
    except Exception as e:
        print(f"Error in get_customer_preferences: {e}")
    return {"cabin_preference": "Economy", "seat_preference": "Aisle"}

def get_customer_frequent_traveler_status(customer_id: int) -> Dict:
    try:
        for customer in customer_data:
            if customer.get('customer_id') == customer_id:
                return {
                    "frequent_traveler_status": customer.get("traveler_info", {}).get("frequent_traveler_status")
                }
    except Exception as e:
        print(f"Error in get_customer_frequent_traveler_status: {e}")
    return {"frequent_traveler_status": "None"}

def get_passport_visa_info(customer_id: int) -> Dict:
    return {"passport_number": "X1234567", "visa_status": "Valid"}

def check_visa_requirements(customer_id: int, destination: str) -> Dict:
    try:
        for customer in customer_data:
            if customer.get('customer_id') == customer_id:
                if customer.get("traveler_info", {}).get("is_blacklisted"):
                    return {"visa_status": "Denied"}
                return {"visa_status": "Approved"}
    except Exception as e:
        print(f"Error in check_visa_requirements: {e}")
    return {"visa_status": "Unknown"}

def get_customer_payment_method(customer_id: int) -> Dict:
    try:
        for customer in customer_data:
            if customer.get('customer_id') == customer_id:
                return {"payment_type": customer.get("payment_method", {}).get("payment_type", "Unknown")}
    except Exception as e:
        print(f"Error in get_customer_payment_method: {e}")
    return {"payment_type": "Unknown"}

def search_regular_flights(origin: str, destination: str, departure_date: str, return_date: str, cabin_preference: str, seat_preference: str) -> Dict:
    try:
        for customer in customer_data:
            if customer.get('user_provided_info', {}).get('origin') == origin and \
               customer.get('user_provided_info', {}).get('destination') == destination:
                return {"flight_number": customer.get('search_results', {}).get('alternate_flights', random.randint(9000, 9999))}
    except Exception as e:
        print(f"Error in search_regular_flights: {e}")
    return {"flight_number": random.randint(9000, 9999)}

def search_priority_flights(origin: str, destination: str, departure_date: str, return_date: str, cabin_preference: str, seat_preference: str) -> Dict:
    try:
        for customer in customer_data:
            if customer.get('user_provided_info', {}).get('origin') == origin and \
               customer.get('user_provided_info', {}).get('destination') == destination:
                return {"flight_number": customer.get('search_results', {}).get('alternate_flights', random.randint(9000, 9999))}
    except Exception as e:
        print(f"Error in search_priority_flights: {e}")
    return {"flight_number": random.randint(9000, 9999)}

def create_booking(flight_number: int) -> Dict:
    try:
        for customer in customer_data:
            if customer.get('user_provided_info', {}).get('flight_number') == flight_number:
                return {"booking_id": customer.get('booking_info', {}).get('booking_id', random.randint(100000, 999999))}
    except Exception as e:
        print(f"Error in create_booking: {e}")
    return {"booking_id": random.randint(100000, 999999)}

def create_booking_with_points(flight_number: int) -> Dict:
    try:
        for customer in customer_data:
            if customer.get('user_provided_info', {}).get('flight_number') == flight_number:
                return {"booking_id": customer.get('booking_info', {}).get('booking_id', random.randint(100000, 999999))}
    except Exception as e:
        print(f"Error in create_booking_with_points: {e}")
    return {"booking_id": random.randint(100000, 999999)}

def add_special_services(booking_id: int, service_type: str) -> Dict:
    try:
        return {"status": "Service Added", "service_type": service_type}
    except Exception as e:
        print(f"Error in add_special_services: {e}")
        return {"status": "Failed", "service_type": service_type}

def notify_airport_ground_team(customer_id: int, booking_id: int, service_type: str) -> Dict:
    try:
        return {"status": "Airport Notified", "customer_id": customer_id, "booking_id": booking_id, "service_type": service_type}
    except Exception as e:
        print(f"Error in notify_airport_ground_team: {e}")
        return {"status": "Failed", "customer_id": customer_id, "booking_id": booking_id, "service_type": service_type}


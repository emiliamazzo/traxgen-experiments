from typing import Dict
import json
import os
import random

# Load customer data
current_dir = os.path.dirname(os.path.abspath(__file__))
customer_data_path = os.path.join(current_dir, "..", "data", "customer.json")

with open(customer_data_path, 'r') as f:
    customer_data = json.load(f)

def get_booking_details(customer_id: int) -> Dict:
    for customer in customer_data:
        if customer['customer_id'] == customer_id:
            b = customer.get('booking_info', {})
            return {
                "booking_id": b.get("booking_id"),
                "origin": b.get("origin"),
                "destination": b.get("destination")
            }
    return {}

def check_flight_status(flight_number: int, flight_date: str) -> Dict:
    for customer in customer_data:
        b = customer.get("booking_info", {})
        if b.get("flight_number") == flight_number and b.get("flight_date") == flight_date:
            f = customer.get("flight_info", {})
            return {
                "status": f.get("status", "On Time"),
                "estimated_delay_minutes": f.get("estimated_delay_minutes", 0),
                "delay_reason": f.get("delay_reason", "None")
            }
    return {"status": "On Time", "estimated_delay_minutes": 0, "delay_reason": "None"}

def notify_customer_disruption(customer_id: int, flight_number: int, status: str, delay_reason: str = None, estimated_delay_minutes: int = None) -> Dict:
    return {
        "notified": True,
        "customer_id": customer_id,
        "flight_number": flight_number,
        "status": status,
        "reason": delay_reason,
        "delay_minutes": estimated_delay_minutes
    }

def ask_rebooking_preference(customer_id: int) -> Dict:
    for customer in customer_data:
        if customer['customer_id'] == customer_id:
            return {"wants_rebook": customer.get("user_provided_info", {}).get("wants_rebook", False)}
    return {"wants_rebook": False}

def search_alternate_flights(origin: str, destination: str, flight_date: str, cabin_class: str) -> Dict:
    for customer in customer_data:
        if customer.get("booking_info", {}).get("origin") == origin and \
           customer.get("booking_info", {}).get("destination") == destination:
            return {"alternate_flights": [customer.get("search_results", {}).get("alternate_flights", random.randint(5000, 5999))]}
    return {"alternate_flights": [random.randint(5000, 5999)]}

def offer_flight_options_to_customer(customer_id: int, flights: list) -> Dict:
    for customer in customer_data:
        if customer['customer_id'] == customer_id:
            return {"selected_flight_id": customer.get("user_provided_info", {}).get("selected_flight_id", flights[0] if flights else random.randint(5000, 5999))}
    return {"selected_flight_id": flights[0] if flights else random.randint(5000, 5999)}

def create_rebooking(original_booking_id: int, new_flight_id: int) -> Dict:
    for customer in customer_data:
        if customer.get("booking_info", {}).get("booking_id") == original_booking_id:
            return {
                "new_booking_id": random.randint(100000, 999999),
                "fare_difference": customer.get("search_results", {}).get("fare_difference", round(random.uniform(-100, 300), 2))
            }
    return {"new_booking_id": random.randint(100000, 999999), "fare_difference": round(random.uniform(-100, 300), 2)}

def process_fare_difference(customer_id: int, fare_difference: float) -> Dict:
    return {"status": "Processed", "customer_id": customer_id, "amount": fare_difference}

def check_overnight_need(estimated_delay_minutes: int) -> Dict:
    return {"needs_overnight_accommodation": estimated_delay_minutes >= 360}

def arrange_accommodation(customer_id: int) -> Dict:
    for customer in customer_data:
        if customer['customer_id'] == customer_id:
            return {"hotel_booking_id": customer.get("search_results", {}).get("hotel_booking_id", random.randint(10000, 99999))}
    return {"hotel_booking_id": random.randint(10000, 99999)}

def arrange_transport(customer_id: int, hotel_booking_id: int) -> Dict:
    return {"status": "Transport Arranged", "hotel_booking_id": hotel_booking_id}

def issue_meal_vouchers(customer_id: int, delay: int) -> Dict:
    return {"voucher_codes": [f"MEAL{random.randint(1000,9999)}"] if delay >= 180 else []}

def offer_compensation(customer_id: int, delay_reason: str, extra_miles: int = 0) -> Dict:
    return {"compensation_details": f"Compensated for {delay_reason}, bonus miles: {extra_miles}"}



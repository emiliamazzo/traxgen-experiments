from typing import Dict
import json
import os
import random

# Load customer data
current_dir = os.path.dirname(os.path.abspath(__file__))
customer_data_path = os.path.join(current_dir, "..", "data", "customer.json")

with open(customer_data_path, 'r') as f:
    customer_data = json.load(f)

def get_customer_loyalty_info(customer_id: int) -> Dict:
    for customer in customer_data:
        if customer['customer_id'] == customer_id:
            info = customer.get("traveler_info", {})
            return {
                "frequent_flyer_status": info.get("frequent_traveler_status", "None"),
                "loyalty_points": info.get("loyalty_points", 0)
            }
    return {"frequent_flyer_status": "None", "loyalty_points": 0}

def get_booking_details(customer_id: int) -> Dict:
    for customer in customer_data:
        if customer['customer_id'] == customer_id:
            booking = customer.get("booking_info", {})
            return {
                "booking_id": booking.get("booking_id", random.randint(100000, 999999)),
                "booking_date": booking.get("flight_date", "2025-06-01"),
                "payment_method": customer.get("payment_method", {}).get("payment_type", "Unknown"),
                "total_paid": booking.get("total_paid", 0.0),
                "is_refundable": booking.get("is_refundable", False),
                "purchased_insurance": booking.get("purchased_insurance", False),
                "booking_channel": "Web"
            }
    return {}

def check_cancellation_policy(booking_id: int) -> Dict:
    return {"is_refundable": random.choice([True, False])}

def calculate_cancellation_fee(booking_id: int) -> Dict:
    return {"cancellation_fee": round(random.uniform(50.0, 300.0), 2)}

def waive_cancellation_fee(loyalty_points: int, booking_id: int) -> Dict:
    fee_waived = loyalty_points >= 10000
    return {"fee_waived": fee_waived}

def offer_alternate_flight_options(customer_id: int, original_booking_id: int) -> Dict:
    return {"flight_options": [random.randint(9000, 9999) for _ in range(3)]}

def process_flight_change(old_booking_id: int) -> Dict:
    return {"status": "Flight Changed", "new_booking_id": random.randint(100000, 999999)}

def cancel_flight(booking_id: int) -> Dict:
    return {"status": "Flight Cancelled", "booking_id": booking_id}

def get_customer_payment_method(customer_id: int, booking_id: int) -> Dict:
    for customer in customer_data:
        if customer['customer_id'] == customer_id:
            return {"payment_type": customer.get("payment_method", {}).get("payment_type", "Unknown")}
    return {"payment_type": "Unknown"}

def process_refund(booking_id: int, payment_method: str) -> Dict:
    return {"status": "Refund Processed", "booking_id": booking_id, "method": payment_method}

def issue_travel_credit(customer_id: int, amount: float) -> Dict:
    return {"status": "Credit Issued", "customer_id": customer_id, "amount": amount}


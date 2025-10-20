import json

routine_data = {
    "book_flight": json.load(open("../test_data/workflows/complex/book_flight.json")),
    "cancel_flight": json.load(open("../test_data/workflows/complex/cancel_flight.json")),
    "flight_disruption": json.load(open("../test_data/workflows/complex/flight_disruption.json")),

}

required_fields = ['agent_sequence', "booking_info['origin']", "user_provided_info['seat_preference']", "flight_info['estimated_delay_minutes']", "flight_info['delay_reason']", "user_provided_info['flight_number']", "user_provided_info['departure_date']", "traveler_info['special_assistance']", "search_results['hotel_booking_id']", "booking_info['total_paid']", "search_results['fare_difference']", "user_provided_info['return_date']", "search_results['alternate_flights']", "payment_method['payment_type']", "user_provided_info['cabin_preference']", "traveler_info['loyalty_points']", "user_provided_info['change_flight']", "booking_info['booking_id']", "booking_info['flight_number']", "flight_info['status']", "user_provided_info['wants_rebook']", "booking_info['flight_date']", "booking_info['destination']", 'customer_id', "user_provided_info['destination']", "traveler_info['is_blacklisted']", "user_provided_info['selected_flight_id']", "user_provided_info['origin']", "booking_info['cabin_class']", "traveler_info['frequent_traveler_status']", "booking_info['is_refundable']", "booking_info['purchased_insurance']", "booking_info['compensation_allowed']" ]

origin_airport_options = {
    "JFK": 0.2,
    "SFO": 0.15,
    "ORD": 0.12,
    "ATL": 0.1,
    "SEA": 0.1,
    "LAX": 0.08,
    "MIA": 0.08,
    "BOS": 0.07,
    "CLT": 0.05,
    "RDU": 0.05
}

destination_airport_options = {
    "EZE": 0.2,
    "LHR": 0.15,
    "CDG": 0.12,
    "DXB": 0.1,
    "NRT": 0.1,
    "SYD": 0.08,
    "FRA": 0.08,
    "YYZ": 0.07,
    "MAD": 0.05,
    "GRU": 0.05
}

##lists must be put as tuples because lists can't be dict keys. we take care of this behind the scenes
template = {"agent_sequence": {('book_flight'): 100, ('cancel_flight'): 100, ('flight_disruption'): 100,
                               ('book_flight', 'cancel_flight'): 50,
                              ('book_flight', 'flight_disruption'): 50},
            "customer_id": {'random_int(1000000, 9999999)': 1.0},
            "traveler_info['special_assistance']": {'null': 0.5, 'Wheelchair': 0.3, 'Visual Assistance': 0.2},
            "traveler_info['frequent_traveler_status']": {'Gold': 0.4, 'Platinum': 0.3, 'null': 0.3},
            "traveler_info['loyalty_points']": {'random_int(0, 12000)': 1.0},
            "traveler_info['is_blacklisted']": {'true': 0.1, 'false': 0.9},
            "booking_info['booking_id']": {'random_int(1000000, 99999999)': 1.0},
            "booking_info['total_paid']": {'random_float(10.0, 10000.0)': 1.0},
            "booking_info['origin']": origin_airport_options,
            "booking_info['destination']": destination_airport_options,
            "payment_method['payment_type']": {'Points': 0.3, 'Credit Card': 0.4, 'Debit Card': 0.3},
            "flight_info['estimated_delay_minutes']": {
                'random_int(1, 60)': 0.4,
                'random_int(61, 180)': 0.4,
                'random_int(181, 600)': 0.2
            },
            "flight_info['delay_reason']": {
                'Weather': 0.4,
                'Mechanical': 0.3,
                'Crew Issue': 0.2,
                'Air Traffic Control': 0.1
            },
            "search_results['hotel_booking_id']": {'random_int(500000, 999999)': 1.0},
            "search_results['fare_difference']": {'random_float(-150.0, 300.0)': 1.0},
            "booking_info['flight_number']": {'random_int(100, 9999)': 1.0},
            "booking_info['cabin_class']": {'Economy': 0.5,'Business': 0.3,'First': 0.2},
            "flight_info['status']": {'Cancelled': 0.3,'Delayed': 0.5,'On Time': 0.2},
            "booking_info['flight_date']": {"random_date('2025-06-01', '2025-07-15')": 1.0},
            "booking_info['is_refundable']": {'true': 0.5, 'false': 0.5},
            "booking_info['purchased_insurance']": {'true': 0.2, 'false': 0.8},
            "booking_info['compensation_allowed']":{
                'random_int(0, 100)': 0.4,
                'random_int(101, 200)': 0.4,
                'random_int(201, 1000)': 0.2
            },
            
            "user_provided_info['selected_flight_id']": {
                    'same_as': "search_results['alternate_flights']",  
                    'probability': 1
            }, 
            
            "user_provided_info['origin']": {
                    'same_as': "booking_info['origin']",  
                    'probability': 1
                },
            "user_provided_info['destination']": {
                    'same_as': "booking_info['destination']",  
                    'probability': 1
                },
            "user_provided_info['departure_date']": {
                    'same_as': "booking_info['flight_date']",  
                    'probability': 1
                },
            "user_provided_info['return_date']": {"random_date('2025-08-01', '2025-08-15')": 1.0},
            "user_provided_info['flight_number']": {
                    'same_as': "booking_info['flight_number']",  
                    'probability': 1
                },
            "user_provided_info['cabin_preference']": {
                    'same_as': "booking_info['cabin_class']",  
                    'probability': 1
                },
            "search_results['alternate_flights']": {'random_int(100, 9999)': 1.0},
            "user_provided_info['seat_preference']": {'Window': 0.4, 'Aisle': 0.4, 'Middle': 0.2},
            "user_provided_info['change_flight']": {'true': 0.3, 'false': 0.7},
            "user_provided_info['wants_rebook']": {
                'true': 0.75,
                'false': 0.25
            },
        }

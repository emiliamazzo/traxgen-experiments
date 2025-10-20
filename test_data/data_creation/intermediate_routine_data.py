import json

routine_data = {
    "update_address": json.load(open("../test_data/workflows/intermediate/update_address.json")),
    "submit_time_off_request": json.load(open("../test_data/workflows/intermediate/submit_time_off_request.json")),
    "account_suspension_request": json.load(open("../test_data/workflows/intermediate/account_suspension_request.json")),

}

required_fields = [
    'agent_sequence', 
    "user_provided_info['suspension_type']", 
    "vacation['pto_balance']", 
    'manager_id', 
    "vacation['leave_request_id']", 
    "user_provided_info['new_phone']", 
    "user_provided_info['reactivation_date']", 
    'employment_type', 
    'has_contact_info', 
    'validation_status', 
    "user_provided_info['suspension_reason']", 
    "user_provided_info['address']", 
    "suspension['suspension_id']", 
    "user_provided_info['end_date']", 
    "suspension['suspension_status']", 
    'conflict_status', 
    "vacation['pto_balance']", 
    'employee_id', 
    "user_provided_info['start_date']", 
    "vacation['leave_request_id']"
]


address_options = {
    "123 Maple St, Springfield, IL 62704": 0.066,
    "456 Oak Ave, Boston, MA 02118": 0.066,
    "789 Pine Rd, Austin, TX 73301": 0.066,
    "321 Birch Ln, Seattle, WA 98101": 0.066,
    "654 Elm Dr, Denver, CO 80202": 0.066,
    "987 Cedar Blvd, Los Angeles, CA 90001": 0.066,
    "159 Willow Way, Portland, OR 97201": 0.066,
    "432 Rosewood St, Chicago, IL 60601": 0.066,
    "742 Evergreen Terrace, Springfield, USA": 0.066,
    "12 Grimmauld Place, London, UK": 0.066,
    "123 Avenida de la Constitucion, Madrid, Spain": 0.066,
    "456 Rue de Rivoli, Paris, France": 0.066,
    "Baker Street 221B, London, UK": 0.066,
    "567 Neues Rathaus, Munich, Germany": 0.066,
    "890 Avenida Paulista, São Paulo, Brazil": 0.066
}

template = {
    'agent_sequence': {'update_address': 75, 'submit_time_off_request': 75, 'account_suspension_request': 75},
    'employment_type': {'Full Time': 0.8, 'Contractor': 0.2},
    'has_contact_info': {'true': 0.5, 'false': 0.5},
    "vacation['pto_balance']": {'random_int(0, 14)': 1.0},
    "vacation['leave_request_id']": {'random_int(100000, 999999)': 1.0},
    'validation_status': {'invalid': 0.5, 'valid': 0.5},
    'employee_id': {'random_int(1000000, 9999999)': 1.0},
    'manager_id': {'random_int(1000000, 9999999)': 1.0},
    'conflict_status': {'true': 0.5, 'false': 0.5},
    "suspension['suspension_id']": {'random_int(100000, 999999)': 1.0},
    "suspension['suspension_status']": {'suspended': 0.3, 'not suspended': 0.7},
    "user_provided_info['new_phone']": {'random_int(1000000000, 9999999999)': 1.0},
    "user_provided_info['address']": address_options,
    "user_provided_info['start_date']": {"random_date('2025-06-01', '2025-06-15')": 1.0},
    "user_provided_info['end_date']": {"random_date('2025-06-15', '2025-06-30')": 1.0},
    "user_provided_info['suspension_type']": {'temporary': 0.5, 'permanent': 0.5},
    "user_provided_info['suspension_reason']": {
        "Policy Violation": 0.5,
        "Leave of Absence": 0.35,
        "Pending Investigation": 0.15
    },
    "user_provided_info['reactivation_date']": {"random_date('2025-06-01', '2025-06-15')": 1.0}
}





import json

routine_data = {
    "check_order_status": json.load(open("../test_data/workflows/simple/check_order_status.json")),
    "resend_email_receipt": json.load(open("../test_data/workflows/simple/resend_email_receipt.json")),
    "check_product_availability": json.load(open("../test_data/workflows/simple/check_product_availability.json")),

}

required_fields = [
    'agent_sequence',
    'customer_id',
    'order_id',
    'order_status',
    "user_provided_info['order_id']",
    "user_provided_info['product_id']",
    "inventory_info['SKU-1001']['availability']",
    "inventory_info['SKU-1002']['availability']",
    "inventory_info['SKU-1003']['availability']",
    "inventory_info['SKU-1004']['availability']",
    "inventory_info['SKU-1005']['availability']",
]

template = {
    'customer_id': {'random_int(10000000, 99999999)': 1.0},
    'agent_sequence': {'check_order_status': 50, 'resend_email_receipt': 50, 'check_product_availability' : 50},
    'order_status': {
        'Pending': 0.1,
        'Processing': 0.3,
        'Shipped': 0.2,
        'Delivered': 0.25,
        'Cancelled': 0.15
    },
    'order_id': {'random_int(10000, 99999)': 1.0},
    "user_provided_info['order_id']": {
        'same_as': 'order_id',
        'probability': 0.5
    },
    "user_provided_info['product_id']": {
        'SKU-1001': 0.2,
        'SKU-1002': 0.2,
        'SKU-1003': 0.2,
        'SKU-1004': 0.2,
        'SKU-1005': 0.2
    },
    "inventory_info['SKU-1001']['availability']": {'12': 1.0},
    "inventory_info['SKU-1002']['availability']": {'4': 1.0},
    "inventory_info['SKU-1003']['availability']": {'0': 1.0},
    "inventory_info['SKU-1004']['availability']": {'7': 1.0},
    "inventory_info['SKU-1005']['availability']": {'2': 1.0}
}
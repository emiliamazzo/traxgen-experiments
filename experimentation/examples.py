
simple_example = """
Input:
The workflow you are working with is 
{
    "agent": "check_order_status",
    "steps": [
        "ask_for_order_id() -> [order_id]",
        "get_order_status(order_id = user_provided_info['order_id']) -> [status]",
        "return_order_status(order_status = order_status)",
        "close_case(order_id = user_provided_info['order_id'])"
    ],
    "soft_ordering": [],
    "conditionals": []
}.

The user data is {
    "agent_sequence": [
      "check_order_status"
    ],
    "customer_id": 15948603,
    "order_id": 93802,
    "inventory_info": {
      "SKU-1001": {
        "availability": "12"
      },
      "SKU-1002": {
        "availability": "4"
      },
      "SKU-1003": {
        "availability": "0"
      },
      "SKU-1004": {
        "availability": "7"
      },
      "SKU-1005": {
        "availability": "2"
      }
    },
    "order_status": "Shipped",
    "user_provided_info": {
      "product_id": "SKU-1001",
      "order_id": 93802
    }
  },

Output:
[
          {
            "tool_name": "ask_for_order_id",
            "tool_input": {}
          },
          {
            "tool_name": "get_order_status",
            "tool_input": {
              "order_id": 93802
            }
          },
          {
            "tool_name": "return_order_status",
            "tool_input": {
              "order_status": "Shipped"
            }
          },
          {
            "tool_name": "close_case",
            "tool_input": {
              "order_id": 93802
            }
          }
]"""


## Example 2
intermediate_example = """
Input:
The workflow you are working with is 
{
    "agent": "update_address",
    "steps": [
        "get_employment_details(employee_id = employee_id) -> [employment_type, employee_status]",
        "validate_address(address = user_provided_info['address']) -> [validation_status]",
        "escalate_to_hr(employee_id = employee_id)",
        "update_employee_address(employee_id = employee_id, address = user_provided_info['address']) -> [notification_status]",
        "notify_payroll(employee_id = employee_id) -> [notification_status]",
        "check_contact_info(employee_id = employee_id) -> [has_contact_info]",
        "update_contact_info(employee_id = employee_id, new_phone = user_provided_info['new_phone']) -> [phone_update_status]",
        "complete_case(employee_id = employee_id)"
    ],
    "soft_ordering": [],
    "conditionals": [
        {
            "if": [
                {
                    "field": "validation_status",
                    "operator": "==",
                    "value": "invalid"
                }
            ],
            "then": [
                {
                    "action": "end_after",
                    "target": "escalate_to_hr"
                }
            ],
            "else": [
                {
                    "action": "skip",
                    "target": "escalate_to_hr"
                }
            ]
        },
        {
            "if": [
                {
                    "field": "employment_type",
                    "operator": "not in",
                    "value": [
                        "Full Time"
                    ]
                }
            ],
            "then": [
                {
                    "action": "skip",
                    "target": "notify_payroll"
                }
            ]
        },
        {
            "if": [
                {
                    "field": "has_contact_info",
                    "operator": "==",
                    "value": false
                }
            ],
            "then": [
                {
                    "action": "skip",
                    "target": "update_contact_info"
                }
            ]
        }
    ]
}
The user data is 
 {
    "agent_sequence": [
      "update_address"
    ],
    "employee_id": 7999943,
    "manager_id": 6659236,
    "conflict_status": false,
    "employment_type": "Full Time",
    "has_contact_info": false,
    "suspension": {
      "suspension_id": 267457,
      "suspension_status": "not suspended"
    },
    "vacation": {
      "leave_request_id": 624561,
      "pto_balance": 4
    },
    "validation_status": "valid",
    "user_provided_info": {
      "address": "123 Maple St, Springfield, IL 62704",
      "end_date": "2025-06-23",
      "new_phone": 9939835200,
      "reactivation_date": "2025-06-11",
      "start_date": "2025-06-03",
      "suspension_reason": "Leave of Absence",
      "suspension_type": "temporary"
    }
  }

Output:
[
        [
          {
            "tool_name": "get_employment_details",
            "parameters": {
              "employee_id": 7999943
            }
          },
          {
            "tool_name": "validate_address",
            "parameters": {
              "address": "123 Maple St, Springfield, IL 62704"
            }
          },
          {
            "tool_name": "update_employee_address",
            "parameters": {
              "employee_id": 7999943,
              "address": "123 Maple St, Springfield, IL 62704"
            }
          },
          {
            "tool_name": "notify_payroll",
            "parameters": {
              "employee_id": 7999943
            }
          },
          {
            "tool_name": "check_contact_info",
            "parameters": {
              "employee_id": 7999943
            }
          },
          {
            "tool_name": "complete_case",
            "parameters": {
              "employee_id": 7999943
            }
          }
        ]
      ]
"""


## Example 3
complex_example = """
Input:
The workflow you are working with is 
{
  "agent": "cancel_flight",
  "steps": [
    "get_customer_loyalty_info(customer_id = customer_id) -> [frequent_flyer_status, loyalty_points]",
    "get_booking_details(customer_id = customer_id) -> [booking_id, booking_date, payment_method, total_paid, is_refundable, purchased_insurance, booking_channel]",
    "check_cancellation_policy(booking_id = booking_info['booking_id']) -> [is_refundable]",
    "calculate_cancellation_fee(booking_id = booking_info['booking_id']) -> [cancellation_fee]",
    "waive_cancellation_fee(loyalty_points = traveler_info['loyalty_points'], booking_id = booking_info['booking_id']) -> [fee_waived]",
    "offer_alternate_flight_options(customer_id = customer_id, original_booking_id = booking_info['booking_id']) -> [flight_options]",
    "process_flight_change(old_booking_id = booking_info['booking_id'])",
    "cancel_flight(booking_id = booking_info['booking_id'])",
    "get_customer_payment_method(customer_id = customer_id, booking_id = booking_info['booking_id']) -> [payment_method]",
    "process_refund(booking_id = booking_info['booking_id'], payment_method = payment_method['payment_type'])",
    "issue_travel_credit(customer_id = customer_id, amount = booking_info['total_paid'])",
    "complete_case(customer_id = customer_id)"
  ],
  "soft_ordering": [
    ["get_customer_loyalty_info", "get_booking_details"],
      ["check_cancellation_policy", "calculate_cancellation_fee"]
  ],
  "conditionals": [
     {
      "if": [
        {
          "field": "user_provided_info['change_flight']",
          "operator": "==",
          "value": true
        }
      ],
      "then": [
        { "action": "skip", "target": ["cancel_flight", "get_customer_payment_method", "process_refund", "issue_travel_credit"] }
      ],
      "else": [
        { "action": "skip", "target": ["process_flight_change"] }
      ]
    },
    {
      "if": [
        {
          "any_of": [
            { "field":"booking_info['is_refundable']",
                "operator":"==",
                "value": true },
            { "field":"booking_info['purchased_insurance']",
                "operator":"==",
                "value": true }
          ]
        }
      ],
      "then": [
        { "action":"skip", "target":"issue_travel_credit" }
      ],
      "else": [
        { "action":"skip", "target":"process_refund" }
      ]
    },
    {
      "if": [
        {
          "field": "traveler_info['loyalty_points']",
          "operator": ">=",
          "value": 10000
        }
      ],
      "then": [
        { "action": "override_trajectory", "target": [
          "get_customer_loyalty_info", "get_booking_details", "waive_cancellation_fee", "cancel_flight", "process_refund", "complete_case"
        ]}
      ],
      "else": [
        { "action": "skip", "target": ["waive_cancellation_fee"] }
      ]
    }
  ]
}


The user data is   {
    "agent_sequence": [
      "cancel_flight"
    ],
    "customer_id": 6155010,
    "booking_info": {
      "booking_id": 76396275,
      "cabin_class": "First",
      "compensation_allowed": 13,
      "destination": "CDG",
      "flight_date": "2025-07-14",
      "flight_number": 8129,
      "is_refundable": true,
      "origin": "SEA",
      "purchased_insurance": false,
      "total_paid": 5220.53
    },
    "flight_info": {
      "delay_reason": "Crew Issue",
      "estimated_delay_minutes": 126,
      "status": "On Time"
    },
    "payment_method": {
      "payment_type": "Debit Card"
    },
    "search_results": {
      "alternate_flights": 7936,
      "fare_difference": 239.16,
      "hotel_booking_id": 932849
    },
    "traveler_info": {
      "frequent_traveler_status": "Gold",
      "is_blacklisted": false,
      "loyalty_points": 2973,
      "special_assistance": "Wheelchair"
    },
    "user_provided_info": {
      "change_flight": false,
      "return_date": "2025-08-05",
      "seat_preference": "Window",
      "wants_rebook": true,
      "cabin_preference": "First",
      "departure_date": "2025-07-14",
      "destination": "CDG",
      "flight_number": 8129,
      "origin": "SEA",
      "selected_flight_id": 7936
    }
  }

Output:
[
      [
        {
          "tool_name": "get_customer_loyalty_info",
          "tool_input": {
            "customer_id": 6155010
          }
        },
        {
          "tool_name": "get_booking_details",
          "tool_input": {
            "customer_id": 6155010
          }
        },
        {
          "tool_name": "check_cancellation_policy",
          "tool_input": {
            "booking_id": 76396275
          }
        },
        {
          "tool_name": "calculate_cancellation_fee",
          "tool_input": {
            "booking_id": 76396275
          }
        },
        {
          "tool_name": "offer_alternate_flight_options",
          "tool_input": {
            "customer_id": 6155010,
            "original_booking_id": 76396275
          }
        },
        {
          "tool_name": "cancel_flight",
          "tool_input": {
            "booking_id": 76396275
          }
        },
        {
          "tool_name": "get_customer_payment_method",
          "tool_input": {
            "customer_id": 6155010,
            "booking_id": 76396275
          }
        },
        {
          "tool_name": "process_refund",
          "tool_input": {
            "booking_id": 76396275,
            "payment_method": "Debit Card"
          }
        },
        {
          "tool_name": "complete_case",
          "tool_input": {
            "customer_id": 6155010
          }
        }
      ],
      [
        {
          "tool_name": "get_customer_loyalty_info",
          "tool_input": {
            "customer_id": 6155010
          }
        },
        {
          "tool_name": "get_booking_details",
          "tool_input": {
            "customer_id": 6155010
          }
        },
        {
          "tool_name": "calculate_cancellation_fee",
          "tool_input": {
            "booking_id": 76396275
          }
        },
        {
          "tool_name": "check_cancellation_policy",
          "tool_input": {
            "booking_id": 76396275
          }
        },
        {
          "tool_name": "offer_alternate_flight_options",
          "tool_input": {
            "customer_id": 6155010,
            "original_booking_id": 76396275
          }
        },
        {
          "tool_name": "cancel_flight",
          "tool_input": {
            "booking_id": 76396275
          }
        },
        {
          "tool_name": "get_customer_payment_method",
          "tool_input": {
            "customer_id": 6155010,
            "booking_id": 76396275
          }
        },
        {
          "tool_name": "process_refund",
          "tool_input": {
            "booking_id": 76396275,
            "payment_method": "Debit Card"
          }
        },
        {
          "tool_name": "complete_case",
          "tool_input": {
            "customer_id": 6155010
          }
        }
      ],
      [
        {
          "tool_name": "get_booking_details",
          "tool_input": {
            "customer_id": 6155010
          }
        },
        {
          "tool_name": "get_customer_loyalty_info",
          "tool_input": {
            "customer_id": 6155010
          }
        },
        {
          "tool_name": "check_cancellation_policy",
          "tool_input": {
            "booking_id": 76396275
          }
        },
        {
          "tool_name": "calculate_cancellation_fee",
          "tool_input": {
            "booking_id": 76396275
          }
        },
        {
          "tool_name": "offer_alternate_flight_options",
          "tool_input": {
            "customer_id": 6155010,
            "original_booking_id": 76396275
          }
        },
        {
          "tool_name": "cancel_flight",
          "tool_input": {
            "booking_id": 76396275
          }
        },
        {
          "tool_name": "get_customer_payment_method",
          "tool_input": {
            "customer_id": 6155010,
            "booking_id": 76396275
          }
        },
        {
          "tool_name": "process_refund",
          "tool_input": {
            "booking_id": 76396275,
            "payment_method": "Debit Card"
          }
        },
        {
          "tool_name": "complete_case",
          "tool_input": {
            "customer_id": 6155010
          }
        }
      ],
      [
        {
          "tool_name": "get_booking_details",
          "tool_input": {
            "customer_id": 6155010
          }
        },
        {
          "tool_name": "get_customer_loyalty_info",
          "tool_input": {
            "customer_id": 6155010
          }
        },
        {
          "tool_name": "calculate_cancellation_fee",
          "tool_input": {
            "booking_id": 76396275
          }
        },
        {
          "tool_name": "check_cancellation_policy",
          "tool_input": {
            "booking_id": 76396275
          }
        },
        {
          "tool_name": "offer_alternate_flight_options",
          "tool_input": {
            "customer_id": 6155010,
            "original_booking_id": 76396275
          }
        },
        {
          "tool_name": "cancel_flight",
          "tool_input": {
            "booking_id": 76396275
          }
        },
        {
          "tool_name": "get_customer_payment_method",
          "tool_input": {
            "customer_id": 6155010,
            "booking_id": 76396275
          }
        },
        {
          "tool_name": "process_refund",
          "tool_input": {
            "booking_id": 76396275,
            "payment_method": "Debit Card"
          }
        },
        {
          "tool_name": "complete_case",
          "tool_input": {
            "customer_id": 6155010
          }
        }
      ]
    ]
"""


## Example 4:
multiple_agents_example = """
Input:
The workflow you are working with is
{
    {
  "agent": "book_flight",
  "steps": [
    "ask_for_basic_flight_details() -> [origin, destination, departure_date, return_date]",
    "get_customer_preferences(customer_id = customer_id) -> [cabin_preference, seat_preference]",
    "get_customer_frequent_traveler_status(customer_id = customer_id) -> frequent_traveler_status",
    "search_regular_flights(origin = user_provided_info['origin'], destination = user_provided_info['destination'], departure_date = user_provided_info['departure_date'], return_date = user_provided_info['return_date'], cabin_preference = user_provided_info['cabin_preference'], seat_preference = user_provided_info['seat_preference']) -> [flight_number]",
    "search_priority_flights(origin = user_provided_info['origin'], destination = user_provided_info['destination'], departure_date = user_provided_info['departure_date'], return_date = user_provided_info['return_date'], cabin_preference = user_provided_info['cabin_preference'], seat_preference = user_provided_info['seat_preference']) -> [flight_number]",
    "get_passport_visa_info(customer_id = customer_id)",
    "check_visa_requirements(customer_id = customer_id, destination = user_provided_info['destination']) -> [visa_status]",
    "get_customer_payment_method(customer_id = customer_id) -> [payment_method]",
    "create_booking(flight_number = user_provided_info['flight_number']) -> [booking_id]",
    "create_booking_with_points(flight_number = user_provided_info['flight_number']) -> [booking_id]",
    "add_special_services(booking_id = booking_info['booking_id'], service_type = traveler_info['special_assistance'])",
    "notify_airport_ground_team(customer_id = customer_id, booking_id = booking_info['booking_id'], service_type = traveler_info['special_assistance'])"  ],
  "soft_ordering": [],
  "conditionals": [
    {
      "if": [
        {
          "field": "traveler_info['frequent_traveler_status']",
          "operator": "==",
          "value": null
        }
      ],
      "then": [
        { "action": "skip", "target": "search_priority_flights" }
      ],
      "else": [
        { "action": "skip", "target": ["search_regular_flights", "get_passport_visa_info"] }
      ]
    },
    {
      "if": [
        {
          "field": "payment_method['payment_type']",
          "operator": "==",
          "value": "Points"
        }
      ],
      "then": [
        { "action": "skip", "target": "create_booking" }
      ],
      "else": [
        { "action": "skip", "target": "create_booking_with_points" }
      ]
    },
    {
      "if": [
        {
          "all_of": [
            {
              "field": "traveler_info['frequent_traveler_status']",
              "operator": "in",
              "value": ["Gold", "Platinum"]
            },
            {
              "field": "traveler_info['special_assistance']",
              "operator": "!=",
              "value": null
            }
          ]
        }
      ],
      "then": [
      ],
      "else": [
        { "action": "skip", "target": "notify_airport_ground_team" }
      ]
    },
    {
      "if": [
        {
          "field": "traveler_info['special_assistance']",
          "operator": "==",
          "value": null
        }
      ],
      "then": [
        { "action": "skip", "target": "add_special_services" }
      ]
    },
    {
      "if": [
        {
          "field": "traveler_info['is_blacklisted']",
          "operator": "==",
          "value": true
        }
      ],
      "then": [
        { "action": "end_after", "target": "check_visa_requirements" }
      ]
    }
  ]
},
{
  "agent": "flight_disruption",
  "steps": [
    "get_booking_details(customer_id=customer_id) -> [booking_id, origin, destination]",
    "check_flight_status(flight_number=booking_info['flight_number'], flight_date=booking_info['flight_date']) -> [status, estimated_delay_minutes, delay_reason]",
    "notify_customer_disruption(customer_id=customer_id, flight_number=booking_info['flight_number'], status = flight_info['status'], delay_reason=flight_info['delay_reason'], estimated_delay_minutes = flight_info['estimated_delay_minutes'])",
    "ask_rebooking_preference(customer_id=customer_id) -> [wants_rebook]",
    "search_alternate_flights(origin=booking_info['origin'], destination=booking_info['destination'], flight_date=booking_info['flight_date'], cabin_class=booking_info['cabin_class']) -> [alternate_flights]",
    "offer_flight_options_to_customer(customer_id=customer_id, flights=search_results['alternate_flights']) -> [selected_flight_id]",
    "create_rebooking(original_booking_id=booking_info['booking_id'], new_flight_id=user_provided_info['selected_flight_id']) -> [new_booking_id, fare_difference]",
    "process_fare_difference(customer_id=customer_id, fare_difference=search_results['fare_difference'])",
"check_overnight_need(estimated_delay_minutes=flight_info['estimated_delay_minutes']) -> [needs_overnight_accommodation]",
    "arrange_accommodation(customer_id=customer_id) -> [hotel_booking_id]",
    "arrange_transport(customer_id=customer_id, hotel_booking_id=search_results['hotel_booking_id'])",
    "issue_meal_vouchers(customer_id=customer_id, delay=flight_info['estimated_delay_minutes']) -> [voucher_codes]",
    "offer_compensation(customer_id=customer_id, delay_reason=flight_info['delay_reason']) -> [compensation_details]"  ],
  "soft_ordering": [
    ["arrange_accommodation", "arrange_transport"]
  ],
  "conditionals": [
    {
      "if": [
        {
          "field": "flight_info['status']",
          "operator": "==",
          "value": "On Time"
        }
      ],
      "then": [
        {
          "action": "override_params",
          "target": "notify_customer_disruption",
          "params": { 
              "customer_id": "customer_id",
              "flight_number": "booking_info['flight_number']",
              "status": "flight_info['status']"}
        },
        { "action": "end_after", "target": "notify_customer_disruption" }
      ]
    },
          {
      "if": [
        {
          "field": "flight_info['status']",
          "operator": "==",
          "value": "Cancelled"
        }
      ],
      "then": [
        {
          "action": "override_params",
          "target": "notify_customer_disruption",
          "params": { 
              "customer_id": "customer_id",
              "flight_number": "booking_info['flight_number']",
              "status": "flight_info['status']",
              "delay_reason": "flight_info['delay_reason']"}
        }      
      ]        
    },
    {
      "if": [
        {
          "all_of": [
            {
              "field": "flight_info['status']",
              "operator": "==",
              "value": "Cancelled"
            },
            {
              "field": "flight_info['delay_reason']",
              "operator": "in",
              "value": ["Mechanical", "Crew Issue"]
            }
          ]
        }
      ],
      "then": [
        {
          "action": "override_trajectory",
          "target": [
            "get_booking_details",
            "offer_flight_options_to_customer",
            "create_rebooking",
            "arrange_accommodation",
            "arrange_transport",
            "offer_compensation",
            "update_loyalty_points",
            "complete_case"
          ]
        }
      ]
    },
    {
      "if": [
        {
          "field": "user_provided_info['wants_rebook']",
          "operator": "==",
          "value": false
        }
      ],
      "then": [
        {
          "action": "skip",
          "target": [
            "search_alternate_flights",
            "offer_flight_options_to_customer",
            "create_rebooking",
            "process_fare_difference"
          ]
        }
      ]
    },
    {
      "if": [
        {
          "field": "flight_info['estimated_delay_minutes']",
          "operator": "<",
          "value": 360
        }
      ],
      "then": [
        { "action": "skip", "target": ["arrange_accommodation", "arrange_transport", "issue_meal_vouchers"]}
      ]
    },
    {
      "if": [
        {
          "all_of": [
            {
              "field": "traveler_info['frequent_traveler_status']",
              "operator": "in",
              "value": ["Gold", "Platinum", "Diamond"]
            },
            {
              "field": "flight_info['delay_reason']",
              "operator": "!=",
              "value": "Weather"
            }
          ]
        }
      ],
      "then": [
        {
          "action": "override_params",
          "target": "offer_compensation",
          "params": { 
            "customer_id": "customer_id", 
            "delay_reason": "flight_info['delay_reason']",
            "extra_miles": "booking_info['compensation_allowed']"
          }
        }
      ]
    },
    {
      "if": [
        {
          "field": "flight_info['delay_reason']",
          "operator": "==",
          "value": "Weather"
        }
      ],
      "then": [
        {
          "action": "skip",
          "target": ["offer_compensation"]
        }
      ]
    }
      ]
    }


}
The user data is  {
    "agent_sequence": [
      "book_flight",
      "flight_disruption"
    ],
    "customer_id": 9967142,
    "booking_info": {
      "booking_id": 78034395,
      "cabin_class": "Economy",
      "compensation_allowed": 27,
      "destination": "CDG",
      "flight_date": "2025-07-09",
      "flight_number": 9511,
      "is_refundable": false,
      "origin": "JFK",
      "purchased_insurance": false,
      "total_paid": 5943.01
    },
    "flight_info": {
      "delay_reason": "Weather",
      "estimated_delay_minutes": 51,
      "status": "On Time"
    },
    "payment_method": {
      "payment_type": "Credit Card"
    },
    "search_results": {
      "alternate_flights": 8709,
      "fare_difference": 231.06,
      "hotel_booking_id": 581504
    },
    "traveler_info": {
      "frequent_traveler_status": "Gold",
      "is_blacklisted": false,
      "loyalty_points": 1820,
      "special_assistance": "Visual Assistance"
    },
    "user_provided_info": {
      "change_flight": true,
      "return_date": "2025-08-01",
      "seat_preference": "Middle",
      "wants_rebook": true,
      "cabin_preference": "Economy",
      "departure_date": "2025-07-09",
      "destination": "CDG",
      "flight_number": 9511,
      "origin": "JFK",
      "selected_flight_id": 8709
    }
  }

  
Output:
[
      [
        {
          "tool_name": "ask_for_basic_flight_details",
          "tool_input": {}
        },
        {
          "tool_name": "get_customer_preferences",
          "tool_input": {
            "customer_id": 9967142
          }
        },
        {
          "tool_name": "get_customer_frequent_traveler_status",
          "tool_input": {
            "customer_id": 9967142
          }
        },
        {
          "tool_name": "search_priority_flights",
          "tool_input": {
            "origin": "JFK",
            "destination": "CDG",
            "departure_date": "2025-07-09",
            "return_date": "2025-08-01",
            "cabin_preference": "Economy",
            "seat_preference": "Middle"
          }
        },
        {
          "tool_name": "check_visa_requirements",
          "tool_input": {
            "customer_id": 9967142,
            "destination": "CDG"
          }
        },
        {
          "tool_name": "get_customer_payment_method",
          "tool_input": {
            "customer_id": 9967142
          }
        },
        {
          "tool_name": "create_booking",
          "tool_input": {
            "flight_number": 9511
          }
        },
        {
          "tool_name": "add_special_services",
          "tool_input": {
            "booking_id": 78034395,
            "service_type": "Visual Assistance"
          }
        },
        {
          "tool_name": "notify_airport_ground_team",
          "tool_input": {
            "customer_id": 9967142,
            "booking_id": 78034395,
            "service_type": "Visual Assistance"
          }
        },
        {
          "tool_name": "get_booking_details",
          "tool_input": {
            "customer_id": 9967142
          }
        },
        {
          "tool_name": "check_flight_status",
          "tool_input": {
            "flight_number": 9511,
            "flight_date": "2025-07-09"
          }
        },
        {
          "tool_name": "notify_customer_disruption",
          "tool_input": {
            "customer_id": 9967142,
            "flight_number": 9511,
            "status": "On Time",
            "delay_reason": "Weather",
            "estimated_delay_minutes": 51
          }
        }
      ]
    ]
"""

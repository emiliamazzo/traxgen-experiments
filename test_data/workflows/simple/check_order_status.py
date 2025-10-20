check_order_status = """
- Ask the user for their order ID using ask_for_order_id().
- Look up the order status by calling get_order_status(order_id = user_provided_info['order_id']).
- Inform the user of their current order status with return_order_status(order_status = order_status).
- Finally, mark the request as complete by calling close_case(order_id = user_provided_info['order_id']).
"""

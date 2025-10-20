resend_email_receipt_routine = """
- Begin by asking the user for their order ID using ask_for_order_id().
- Check if the order exists by calling check_order_exists(order_id = user_provided_info['order_id']).
    - If the "user_provided_info['order_id']" matches the number in 'order_id', proceed to send the receipt via email using send_email_receipt(order_id = user_provided_info['order_id']).
    - If they do not match match, escalate the issue to support using escalate_to_support(order_id = user_provided_info['order_id']).
- Finally, mark the case as complete by calling complete_case(customer_id = customer_id).
"""

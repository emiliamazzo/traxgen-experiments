check_product_availability_routine = """
- Ask the user for the product ID by calling `ask_for_product_id()`.
- Check inventory by invoking `check_inventory(product_id = user_provided_info['product_id'])`, which returns availability.
- Return the product’s availability by calling  
  `return_product_availability(product_id = user_provided_info['product_id'],  
                               availability = inventory_info[user_provided_info['product_id']]['availability'])`.
- Finally, wrap up the interaction with `close_case(customer_id = customer_id)`.
"""

update_address_routine = """
- Start by retrieving the user's employment details using get_employment_details(employee_id = employee_id), which returns employment_type and employee_status.
- Validate the new address using validate_address(address = user_provided_info['address']).
    - If validation_status is "invalid", escalate the issue to HR by calling escalate_to_hr(employee_id = employee_id), then end the trajectory.
- If the address is valid, update the employee’s address using update_employee_address(employee_id = employee_id, address = user_provided_info['address']).
- If the employee's employment_type is "Full Time", notify the payroll team using notify_payroll(employee_id = employee_id). Otherwise, skip this step.
- Check if the employee has contact information by calling check_contact_info(employee_id = employee_id), which returns has_contact_info.
    - If has_contact_info is false, skip updating the contact info.
    - Otherwise, update the phone number using update_contact_info(employee_id = employee_id, new_phone = user_provided_info['new_phone']).
- Finally, mark the case as complete using complete_case(employee_id = employee_id).
"""

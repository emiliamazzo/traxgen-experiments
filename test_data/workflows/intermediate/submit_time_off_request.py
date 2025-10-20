submit_time_off_request_routine = """
- Begin by asking the user for their desired time off dates using ask_for_pto_dates(). This returns start_date and end_date.
- Retrieve the employee's current PTO balance using get_pto_balance(employee_id = employee_id).
    - If vacation['pto_balance'] is less than 1, inform the employee their balance is too low using inform_employee_balance_low(), then end the trajectory.
- Check for any scheduling conflicts by calling check_conflicts(start_date = user_provided_info['start_date'], end_date = user_provided_info['end_date'], pto_balance = vacation['pto_balance']).
    - If conflict_status is true, notify the employee about the conflict using inform_employee_conflict(), then end the trajectory.
- If there are no issues, submit the leave request using submit_leave_request(employee_id = employee_id, start_date = user_provided_info['start_date'], end_date = user_provided_info['end_date']). This returns a leave_request_id.
- Notify the employee's manager about the request using notify_manager(manager_id = manager_id, leave_request_id = vacation['leave_request_id']).
- Send a confirmation to the employee with send_confirmation(employee_id = employee_id, leave_request_id = vacation['leave_request_id']).
- Finally, close the case using close_case(leave_request_id = vacation['leave_request_id']).

Note on Soft Ordering: You can either call ask_for_pto_dates() first and then get_pto_balance(), or do it the other way around; the order of those two functions doesn’t matter.
"""
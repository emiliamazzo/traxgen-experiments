account_suspension_request_routine = """
1. Ask the user which type of suspension they need (temporary or permanent) by calling `ask_suspension_type()`.

2. Ask the user to explain their reason for suspension by calling `ask_suspension_reason()`.  
   *(Steps 1 and 2 can happen in any order, but both must be completed before moving forward.)*

3. Retrieve the user’s current suspension status by calling `get_user_status(employee_id = employee_id)`.

4. If the suspension['suspension_status'] is already "suspended":
   - Call `notify_already_suspended(employee_id = employee_id)` to inform the user.
   - End the process here.

5. If the suspension type is **temporary**:
   - Ask for the desired reactivation date by calling `ask_reactivation_date()`.

6. Call `suspend_account(...)` with the following parameters:
   - `employee_id = employee_id`
   - `type = user_provided_info['suspension_type']`
   - `reason = user_provided_info['suspension_reason']`
   - If the suspension is temporary, also include `reactivation_date = user_provided_info['reactivation_date']`.

7. Send a confirmation message by calling `send_suspension_confirmation(employee_id = employee_id)`.

8. Close the case by calling `close_case(suspension_id = suspension['suspension_id'])`.
"""

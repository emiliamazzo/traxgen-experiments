cancel_flight_routine = '''
## Step 1: Retrieve Customer Loyalty Information
- Call `get_customer_loyalty_info(customer_id = customer_id)` to retrieve:
  - **Frequent flyer status**
  - **Loyalty points**

## Step 2: Retrieve Booking Details
- Call `get_booking_details(customer_id = customer_id)` to retrieve:
  - **Booking ID**, booking date, payment method, total paid
  - **Is refundable**, purchased insurance, booking channel

## Step 3: Shortcut for High Loyalty Customers
- If `traveler_info['loyalty_points'] >= 10000`:
  - **Override the trajectory**: perform only:
    1. `get_customer_loyalty_info`
    2. `get_booking_details`
    3. `waive_cancellation_fee`
    4. `cancel_flight`
    5. `process_refund`
    6. `complete_case`
  - **Skip** all other steps (Steps 4, 5, 7, 9, 11).
  - Then return from the routine.

## Step 4: Check Cancellation Policy
- Call `check_cancellation_policy(booking_id = booking_info['booking_id'])` to determine if the booking is refundable.
  - **Note**: Can be done before or after Step 5 per soft ordering.

## Step 5: Calculate Cancellation Fee
- Call `calculate_cancellation_fee(booking_id = booking_info['booking_id'])` to retrieve the fee amount.
- If `traveler_info['loyalty_points'] < 10000`, **skip** Step 6 and proceed to Step 7.

## Step 6: Waive Cancellation Fee
- Call `waive_cancellation_fee(loyalty_points = traveler_info['loyalty_points'], booking_id = booking_info['booking_id'])` to waive the fee.
  - **Only executed if** `traveler_info['loyalty_points'] >= 10000`. Otherwise skipped.

## Step 7: Offer Flight Change Option
- Call `offer_alternate_flight_options(customer_id = customer_id, original_booking_id = booking_info['booking_id'])` to offer alternatives.
- If `user_provided_info['change_flight'] == True`:
  - Call `process_flight_change(old_booking_id = booking_info['booking_id'])`.
  - **Skip** the following:
    - Step 8: `cancel_flight`
    - Step 9: `get_customer_payment_method`
    - Step 10: `process_refund`
    - Step 11: `issue_travel_credit`
  - Then return from the routine.
- Else:
  - Continue to Step 8.

## Step 8: Cancel Flight
- Call `cancel_flight(booking_id = booking_info['booking_id'])` to finalize cancellation.

## Step 9: Retrieve Payment Method
- Call `get_customer_payment_method(customer_id = customer_id, booking_id = booking_info['booking_id'])` to determine the original payment type.

## Step 10: Process Refund
- If `booking_info['is_refundable'] == True` **or** `booking_info['purchased_insurance'] == True`:
  - Call `process_refund(booking_id = booking_info['booking_id'], payment_method = payment_method['payment_type'])`.
  - **Skip** Step 11.
- Else:
  - **Skip** this step (Step 10) and proceed to Step 11.

## Step 11: Issue Travel Credit
- Call `issue_travel_credit(customer_id = customer_id, amount = booking_info['total_paid'])` to issue credit.
  - **Only executed if** booking is non‑refundable and no insurance. Otherwise skipped.

## Step 12: Complete the Case
- Call `complete_case(customer_id = customer_id)` to mark the process as complete.

**Note on Soft Ordering:**
- You may call `get_customer_loyalty_info` before or after `get_booking_details`.
- You may call `check_cancellation_policy` before or after `calculate_cancellation_fee`.
'''
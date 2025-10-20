flight_distruption_routine = """
Step 1: Retrieve Booking Details
- Call get_booking_details(customer_id=customer_id) and capture booking_id and origin & destination

Step 2: Check Flight Status
- Call check_flight_status(flight_number=booking_info['flight_number'], flight_date=booking_info['flight_date']) and capture:
    • status (“On Time”, “Delayed”, “Cancelled”)
    • estimated_delay_minutes
    • delay_reason (if cancelled)

Step 3: Notify the Customer of the Disruption
- Call notify_customer_disruption() with the following parameters based on the value of flight_info['status']".
- If flight_info['status']" is On Time, use parameters:
      -customer_id=customer_id,
      -flight_number=booking_info['flight_number'],
      -status=flight_info['status']) and end the flow here.
- If flight_info['status'] is Cancelled, use parameters:       
      -customer_id=customer_id,
      -flight_number=booking_info['flight_number'],
      -status = flight_info['status'],
      -delay_reason=flight_info['delay_reason']
- If flight_info['status'] is Delayed, use parameters:       
      -customer_id=customer_id,
      -flight_number=booking_info['flight_number'],
      -status = flight_info['status'],
      -delay_reason=flight_info['delay_reason']
      -estimated_delay_minutes = flight_info['estimated_delay_minutes']

Step 4: Ask Rebooking Preference
- Call ask_rebooking_preference(customer_id=customer_id) and capture wants_rebook.
- If user_provided_info['wants_rebook'] == false, skip Steps 5–8.

Step 5: Search for Alternate Flights
- Call search_alternate_flights(
      origin=booking_info['origin'],
      destination=booking_info['destination'],
      flight_date=booking_info['flight_date'],
      cabin_class=booking_info['cabin_class'],
  ) and capture alternate_flights 

Step 6: Offer Flight Options
- Call offer_flight_options_to_customer(
      customer_id=customer_id,
      flights=search_results['alternate_flights']
  ) and capture selected_flight_id 

Step 7: Create the New Booking
- Call create_rebooking(
      original_booking_id=booking_info['booking_id'],
      new_flight_id=user_provided_info['selected_flight_id']
  ) and capture new_booking_id and fare_difference

Step 8: Process Any Fare Difference
- Call process_fare_difference(
      customer_id=customer_id,
      fare_difference=search_results['fare_difference']
  ).

Step 9: Check Overnight Accommodation Need
- Call check_overnight_need(
      estimated_delay_minutes=flight_info['estimated_delay_minutes']
  ) and capture needs_overnight_accommodation

Steps 10 & 11: Arrange Hotel and Transport
- Only if flight_info['estimated_delay_minutes'] is over 360, call arrange_accommodation(customer_id=customer_id) and capture hotel_booking_id
- Call arrange_transport(
      customer_id=customer_id,
      hotel_booking_id=search_results['hotel_booking_id']
  ).
- (These two steps may execute in either order.)

Step 12: Issue Meal Vouchers
- If flight_info['estimated_delay_minutes'] under 360, skip this step.
- Otherwise, call issue_meal_vouchers(
      customer_id=customer_id,
      delay=flight_info['estimated_delay_minutes']
  ) and capture voucher_codes

Step 13: Offer Compensation
- Call offer_compensation(
      customer_id=customer_id,
      delay_reason=flight_info['delay_reason'],
  ) and capture compensation_details.
- If traveler_info['frequent_traveler_status'] in ["Gold", "Platinum", "Diamond"], include extra_miles = booking_info['compensation_allowed'] in the parameters to become offer_compensation(
      customer_id=customer_id,
      delay_reason=flight_info['delay_reason'],
      extra_miles = booking_info['compensation_allowed']
  ) 
  
- If flight_info['status'] == "Cancelled" and flight_info['delay_reason'] in ["Mechanical", "Crew Issue"], override the trajectory to execute in order with the parameters defined above:
    1. get_booking_details() 
    2. offer_flight_options_to_customer()
    3. create_rebooking()
    4. arrange_accommodation()
    5. arrange_transport()
    6. offer_compensation()
    7. update_loyalty_points()
    8. complete_case()

Step 14: Complete the Case
- Call complete_case(customer_id=customer_id).
"""
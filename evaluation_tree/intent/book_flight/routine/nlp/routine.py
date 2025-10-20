routine = '''
## Step 1: Ask for Basic Flight Details
- Call the ask_for_basic_flight_details() function to ask the customer for: Origin, Destination, Departure date, and Return date.

## Step 2: Retrieve Customer Preferences
- Call `get_customer_preferences(customer_id = customer_id)` to check if the customer has preferences for the flight booking.

## Step 3: Check Frequent Traveler Status
- Call `get_customer_frequent_traveler_status(customer_id = customer_id)` to determine if the customer is a frequent traveler.
  - **If frequent traveler status is None**:
    - Proceed to Step 4 (Search Regular Flights).
  - **If frequent traveler status is not None**:
    - Skip Step 4 and Step 6.
    - Proceed to Step 5 (Search Priority Flights).

## Step 4: Search Regular Flights (Only if not a frequent traveler)
- Call `search_regular_flights(origin = user_provided_info['origin'], destination = user_provided_info['destination'], departure_date = user_provided_info['departure_date'], return_date = user_provided_info['return_date'], cabin_preference = user_provided_info['cabin_preference'], seat_preference = user_provided_info['seat_preference'])`.
- Proceed to Step 6.

## Step 5: Search Priority Flights (Only if frequent traveler)
- Call `search_priority_flights(origin = user_provided_info['origin'], destination = user_provided_info['destination'], departure_date = user_provided_info['departure_date'], return_date = user_provided_info['return_date'], cabin_preference = user_provided_info['cabin_preference'], seat_preference = user_provided_info['seat_preference'])`.
- Proceed to Step 7.

## Step 6: Check Passport and Visa Requirements (Only for non-frequent travelers)
- Call `get_passport_visa_info(customer_id = customer_id)` to retrieve passport and visa information.
- Then call `check_visa_requirements(customer_id = customer_id, destination = user_provided_info['destination'])` to determine if a visa is required.
  - **If the customer is blacklisted**: End the flow after this step and notify the customer accordingly.
  - **Otherwise**: Inform the customer about the visa requirement status.
- Proceed to Step 7.

## Step 6: Retrieve Passport and Visa Information
Call get_passport_visa_info(customer_id = customer_id) to retrieve passport and visa information.


## Step 7: Check Visa Requirements
Call check_visa_requirements(customer_id = customer_id, destination = user_provided_info['destination']) to determine if a visa is required.
If the customer is blacklisted (traveler_info['is_blacklisted'] is true): End the flow after this step and notify the customer accordingly.

## Step 8: Retrieve Payment Method and Create Booking
- Call `get_customer_payment_method(customer_id = customer_id)` to get the customer’s payment method.
  - **If the payment method is 'Points'**: Call `create_booking_with_points(flight_number = user_provided_info['flight_number'])`.
  - **Otherwise**: Call `create_booking(flight_number = user_provided_info['flight_number'])`.
- Proceed to Step 9.

## Step 9: Add Special Services
- **If the customer has listed any special assistance needs**: Call `add_special_services(booking_id = booking_info['booking_id'], service_type = traveler_info['special_assistance'])",`.
- Proceed to Step 10.

## Step 10: Notify Airport Ground Team
- **If the customer is Gold or Platinum frequent traveler AND has special assistance needs**:
  - Call `notify_airport_ground_team(customer_id = customer_id, booking_id = booking_info['booking_id'], service_type = traveler_info['special_assistance'])`.



'''

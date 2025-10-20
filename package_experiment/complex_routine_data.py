import sys
import os
import json

return_format = 'data_and_trajectory'


customer_data = json.load(open("../test_data/customer_data/complex_routine.json"))

routine_data = {
    "book_flight": json.load(open("../test_data/workflows/complex/book_flight.json")),
    "cancel_flight": json.load(open("../test_data/workflows/complex/cancel_flight.json")),
    "flight_disruption": json.load(open("../test_data/workflows/complex/flight_disruption.json")),

}

output_path = '../output/complex_routines'

traj_file = 'package.json'

time_file = 'package_time_taken.txt'

avg_time_file = 'package_avg_time.txt'

style = ['google']

unique_identifier = 'customer_id'

total_number = 400
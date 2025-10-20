import sys
import os
import json

return_format = 'data_and_trajectory'


customer_data = json.load(open("../test_data/customer_data/intermediate_routine.json"))

routine_data = {
    "update_address": json.load(open("../test_data/workflows/intermediate/update_address.json")),
    "submit_time_off_request": json.load(open("../test_data/workflows/intermediate/submit_time_off_request.json")),
    "account_suspension_request": json.load(open("../test_data/workflows/intermediate/account_suspension_request.json")),

}

output_path = '../output/intermediate_routines'

traj_file = 'package.json'

time_file = 'package_time_taken.txt'

avg_time_file = 'package_avg_time.txt'

total_number = 225

style = ['google']

unique_identifier = 'employee_id'
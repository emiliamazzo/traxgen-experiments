import sys
import os
import json

return_format = 'data_and_trajectory'


customer_data = json.load(open("../test_data/customer_data/simple_routine.json"))

routine_data = {
    "check_order_status": json.load(open("../test_data/workflows/simple/check_order_status.json")),
    "resend_email_receipt": json.load(open("../test_data/workflows/simple/resend_email_receipt.json")),
    "check_product_availability": json.load(open("../test_data/workflows/simple/check_product_availability.json")),

}

output_path = '../output/simple_routines'

traj_file = 'package.json'

time_file = 'package_time_taken.txt'

avg_time_file = 'package_avg_time.txt'

total_number = 150
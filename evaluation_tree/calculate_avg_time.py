#!/usr/bin/env python3
import os
import json
import glob
import pandas as pd
from collections import defaultdict

# Path to the intent directory
base_path = "intent"

# Dictionary to store time data
time_data = defaultdict(list)

# Walk through all intent directories and find time_taken json files
for intent_dir in glob.glob(f"{base_path}/*/time_taken"):
    intent_name = intent_dir.split("/")[1]  # Extract intent name
    
    # Find all json files in the time_taken directory
    for json_file in glob.glob(f"{intent_dir}/*.json"):
        # Extract model name from filename
        filename = os.path.basename(json_file)
        model_name = filename.replace("_times.json", "")
        
        # Read the JSON file
        with open(json_file, 'r') as f:
            times = json.load(f)
        
        # Add the times to our data structure with metadata
        for record_id, time_value in times.items():
            time_data["intent"].append(intent_name)
            time_data["model"].append(model_name)
            time_data["record_id"].append(record_id)
            time_data["time_taken"].append(time_value)

# Create a pandas DataFrame
df = pd.DataFrame(time_data)

# Calculate average time per model
avg_time_per_model = df.groupby('model')['time_taken'].mean().reset_index()
print("\nAverage time per model:")
print(avg_time_per_model.sort_values('time_taken'))

# Calculate average time per model per intent
avg_time_per_model_intent = df.groupby(['model', 'intent'])['time_taken'].mean().reset_index()
print("\nAverage time per model per intent:")
print(avg_time_per_model_intent.sort_values(['model', 'time_taken']))

# Save the full data to CSV
df.to_csv("time_taken_data.csv", index=False)
print(f"\nFull data saved to time_taken_data.csv")

# Save the average time data to CSV
avg_time_per_model.to_csv("avg_time_per_model.csv", index=False)
print(f"Average time per model saved to avg_time_per_model.csv")

avg_time_per_model_intent.to_csv("avg_time_per_model_intent.csv", index=False)
print(f"Average time per model and intent saved to avg_time_per_model_intent.csv")
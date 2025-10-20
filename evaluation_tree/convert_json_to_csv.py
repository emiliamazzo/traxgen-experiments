#!/usr/bin/env python3
import os
import json
import csv
import glob
from collections import defaultdict

def get_model_name_from_file(filename):
    """Extract model name from the filename."""
    base = os.path.basename(filename)
    if 'nlp_' in base:
        return base.replace('nlp_', '').replace('.json', '')
    return base.replace('.json', '')

def map_intent_to_complexity(intent):
    """Map intent to complexity level."""
    complex_intents = ["book_flight", "cancel_flight", "flight_disruption"]
    intermediate_intents = ["account_suspension_request", "submit_time_off_request", "update_address"]
    simple_intents = ["check_order_status", "check_product_availability", "resend_email_receipt"]
    
    if intent in complex_intents:
        return "complex"
    elif intent in intermediate_intents:
        return "intermediate"
    else:
        return "simple"

def load_ground_truth():
    """Load ground truth trajectories for all complexity levels."""
    ground_truth = {}
    
    # Load simple ground truth
    with open('evaluation_tree/ground_truth_trajectory_tree/simple_gt.json', 'r') as f:
        simple_data = json.load(f)
        for item in simple_data:
            # Extract trajectories from the data structure
            trajectory = extract_trajectory_from_gt(item)
            ground_truth[str(item['customer_id'])] = {
                'routine': 'simple_routines', 
                'ground_truth_trajectory': json.dumps([trajectory])
            }
            
    # Load intermediate ground truth
    with open('evaluation_tree/ground_truth_trajectory_tree/intermediate_gt.json', 'r') as f:
        intermediate_data = json.load(f)
        for item in intermediate_data:
            trajectory = extract_trajectory_from_gt(item)
            ground_truth[str(item['customer_id'])] = {
                'routine': 'intermediate_routines', 
                'ground_truth_trajectory': json.dumps([trajectory])
            }
            
    # Load complex ground truth
    with open('evaluation_tree/ground_truth_trajectory_tree/complex_gt.json', 'r') as f:
        complex_data = json.load(f)
        for item in complex_data:
            trajectory = extract_trajectory_from_gt(item)
            ground_truth[str(item['customer_id'])] = {
                'routine': 'complex_routines', 
                'ground_truth_trajectory': json.dumps([trajectory])
            }
    
    return ground_truth

def extract_trajectory_from_gt(item):
    """Extract trajectory from ground truth item based on its structure."""
    # The actual structure might vary, so you'll need to adjust this based on your data
    trajectory = []

    if 'trajectory' in item:
        if isinstance(item['trajectory'], list) and len(item['trajectory']) > 0:
            trajectory = item['trajectory']
    
    return trajectory

def process_model_outputs(intents_dir='evaluation_tree/intent'):
    """Process all model outputs and create CSV."""
    # Load ground truth data
    ground_truth = load_ground_truth()
    
    # Dictionary to store all data
    all_data = defaultdict(dict)
    
    # Get all intent directories
    intent_dirs = [d for d in os.listdir(intents_dir) if os.path.isdir(os.path.join(intents_dir, d))]
    
    for intent in intent_dirs:
        intent_complexity = map_intent_to_complexity(intent)
        
        output_dir = os.path.join(intents_dir, intent, 'output')
        
        if not os.path.exists(output_dir):
            continue
            
        # Get all model output files
        model_files = glob.glob(os.path.join(output_dir, '*.json'))
        
        for model_file in model_files:
            model_name = get_model_name_from_file(model_file)
            print(f"Processing {model_name} for {intent}")
            with open(model_file, 'r') as f:
                model_data = json.load(f)
                
                for item in model_data:
                    customer_id = str(item['customer_id'])
                    
                    if customer_id not in all_data:
                        all_data[customer_id] = {
                            'customer_id': customer_id,
                            'agent_sequence': f"('{intent}',)",
                            'routine': ground_truth.get(customer_id, {}).get('routine', f"{intent_complexity}_routines")
                        }
                    
                    # Add ground truth trajectory if not already added
                    if 'ground_truth_trajectory' not in all_data[customer_id]:
                        all_data[customer_id]['ground_truth_trajectory'] = ground_truth.get(customer_id, {}).get('ground_truth_trajectory', '[[]]')
                    
                    # Add model output trajectories
                    trajectories = item.get('trajectories', {})
                    model_column = f'py_{model_name}'
                    
                    for model_key, trajs in trajectories.items():
                        # Format as JSON string as in the example CSV
                        trajectory_json = json.dumps(trajs[0] if trajs and len(trajs) > 0 else [])
                        all_data[customer_id][model_column] = trajectory_json
    
    # Create CSV file
    with open('processed_model_outputs_6.csv', 'w', newline='') as csvfile:
        # Define CSV columns
        fieldnames = ['customer_id', 'agent_sequence', 'routine', 'ground_truth_trajectory']
        
        # Add model columns
        model_columns = set()
        for data in all_data.values():
            for key in data.keys():
                if key.startswith('py_'):
                    model_columns.add(key)
        
        fieldnames.extend(sorted(model_columns))
        
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        
        # Write data rows
        for customer_id, data in all_data.items():
            writer.writerow(data)
    
    print(f"CSV file created: processed_model_outputs.csv")

if __name__ == "__main__":
    process_model_outputs()
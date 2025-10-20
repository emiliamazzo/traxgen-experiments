#!/usr/bin/env python3
import os
import subprocess
import json
import glob
import argparse
from tqdm import tqdm

MODELS = [
    # 'mistralai/mistral-7b-instruct',
    'google/gemini-2.0-flash-001',
    'meta-llama/llama-4-maverick',
    # 'deepseek/deepseek-chat-v3-0324',
    'openai/gpt-4.1',
    'claude-3-7-sonnet-20250219' # NEED TO PIP INSTALL OPENAI==0.28.1 FOR THIS TO WORK
]

ROUTINE_TYPES = ['nlp', 'json']

INTENT_DIR = '../evaluation_tree/intent'

def get_intent_directories():
    """Get a list of all intent directories"""
    intent_dirs = []
    for item in os.listdir(INTENT_DIR):
        if os.path.isdir(os.path.join(INTENT_DIR, item)) and not item.startswith('.'):
            intent_dirs.append(item)
    return intent_dirs

def count_customers(intent):
    """Count the number of customers in an intent's customer.json file"""
    customer_file = os.path.join(INTENT_DIR, intent, 'data', 'customer.json')
    if not os.path.exists(customer_file):
        return 0
        
    with open(customer_file, 'r') as f:
        data = json.load(f)
        if isinstance(data, list):
            return len(data)
        elif isinstance(data, dict) and 'customers' in data:
            return len(data['customers'])
        else:
            # Try to count customer_id occurrences
            content = json.dumps(data)
            return content.count('"customer_id"')
    
    return 0

def run_dfs(intent, routine_type, model, start_idx=0, end_idx=None, openai_key=None, 
           claude_key=None, openrouter_key=None, max_steps=15, beam_size=2, debug=False):
    """Run the DFS script with the given parameters"""
    cmd = [
        'python', '-m', 'run_dfs',
        '--intent', intent,
        '--routine_type', routine_type,
        '--model', model,
        '--start_idx', str(start_idx)
    ]
    end_idx = 50
    if end_idx is not None:
        cmd.extend(['--end_idx', str(end_idx)])
    
    if openai_key:
        cmd.extend(['--openai_key', openai_key])
    
    if claude_key:
        cmd.extend(['--claude_key', claude_key])
    
    if openrouter_key:
        cmd.extend(['--openrouter_key', openrouter_key])
    
    cmd.extend(['--max_steps', str(max_steps)])
    cmd.extend(['--beam_size', str(beam_size)])
    
    if debug:
        cmd.append('--debug')
    
    print(f"Running: {' '.join(cmd)}")
    subprocess.run(cmd)

def parse_arguments():
    parser = argparse.ArgumentParser(description='Run DFS for all intents, customers, and models')
    
    parser.add_argument('--openai_key', type=str, default=None,
                        help='OpenAI API key')
    parser.add_argument('--claude_key', type=str, default=None,
                        help='Anthropic API key')
    parser.add_argument('--openrouter_key', type=str, default=None,
                        help='OpenRouter API key')
    parser.add_argument('--max_steps', type=int, default=15,
                        help='Maximum number of steps in the DFS search')
    parser.add_argument('--beam_size', type=int, default=2,
                        help='Beam size for the search')
    parser.add_argument('--debug', action='store_true',
                        help='Enable debug mode')
    parser.add_argument('--specific_intent', type=str, default=None,
                        help='Run only for a specific intent')
    parser.add_argument('--specific_model', type=str, default=None,
                        help='Run only for a specific model')
    parser.add_argument('--specific_routine', type=str, default=None, choices=['nlp', 'json'],
                        help='Run only for a specific routine type')
    parser.add_argument('--batch_size', type=int, default=None,
                        help='Number of customers to process in each batch')
                        
    return parser.parse_args()

def main():
    args = parse_arguments()
    
    # get intents
    if args.specific_intent:
        intents = [args.specific_intent]
    else:
        intents = get_intent_directories()
    
    # get models
    if args.specific_model:
        models = [args.specific_model]
    else:
        models = MODELS
    
    # get routine types
    if args.specific_routine:
        routine_types = [args.specific_routine]
    else:
        routine_types = ROUTINE_TYPES
    
    print(f"Running DFS for {len(intents)} intents, {len(models)} models, and {len(routine_types)} routine types")
    
    total_runs = 0
    
    # iterate through each intent, routine type, and model
    for intent in intents:
        num_customers = count_customers(intent)
        
        if num_customers == 0:
            print(f"No customers found for intent: {intent}")
            continue
            
        print(f"\nIntent: {intent} with {num_customers} customers")
        
        for routine_type in routine_types:
            print(f"\nRoutine type: {routine_type}")
            
            for model in tqdm(models, desc="Models"):
                print(f"\nRunning model: {model}")
                
                if args.batch_size:
                    # process in batches
                    for start_idx in range(0, num_customers, args.batch_size):
                        end_idx = min(start_idx + args.batch_size, num_customers)
                        print(f"Processing customers {start_idx} to {end_idx-1}")
                        
                        run_dfs(
                            intent=intent,
                            routine_type=routine_type,
                            model=model,
                            start_idx=start_idx,
                            end_idx=end_idx-1,
                            openai_key=args.openai_key,
                            claude_key=args.claude_key,
                            openrouter_key=args.openrouter_key,
                            max_steps=args.max_steps,
                            beam_size=args.beam_size,
                            debug=args.debug
                        )
                        
                        total_runs += 1
                else:
                    # process all customers at once
                    run_dfs(
                        intent=intent,
                        routine_type=routine_type,
                        model=model,
                        openai_key=args.openai_key,
                        claude_key=args.claude_key,
                        openrouter_key=args.openrouter_key,
                        max_steps=args.max_steps,
                        beam_size=args.beam_size,
                        debug=args.debug
                    )
                    
                    total_runs += 1
    
    print(f"\nCompleted {total_runs} runs!")

if __name__ == "__main__":
    main() 
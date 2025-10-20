from DFS import DFS_tree_search   # DFS_tree_search is defined here
from Model.chatgpt_function_model import ChatGPTFunction, DEBUG, debug_print, logger  # Added debug_print and logger
from Model.davinci_model import Davinci
from Env.env_wrapper import CustomEnv
import json
import argparse
import os
import pathlib
import time 
import logging
from tqdm import tqdm  



def extract_action_sequence(candidate):
    """
    Extracts a clean sequence of actions from a candidate trajectory.
    
    Args:
        candidate: The trajectory data from DFS_tree_search.to_json()
        
    Returns:
        List of strings in format: 'function_name(param1=value1, param2=value2, ...)'
    """
    action_sequence = []
    
    # flatten the candidate if needed
    if isinstance(candidate, list) and len(candidate) > 0 and isinstance(candidate[0], list):
        candidate = candidate[0]  
    
    for i in range(len(candidate) - 1):
        node = candidate[i]
        next_node = candidate[i+1]
        
        # look for Action followed by Action Input pattern
        if node.get('node_type') == 'Action' and next_node.get('node_type') == 'Action Input':
            action_name = node.get('description', '')
            action_input_str = next_node.get('description', '{}')
            
            try:
                # parse the action input JSON
                if type(action_input_str) == str:
                    action_input = json.loads(action_input_str)
                else:
                    action_input = action_input_str
                
                # format parameters as key=value pairs
                params = []
                for key, value in action_input.items():
                    if isinstance(value, str):
                        # for string values, keep the quotes but truncate if too long
                        value_str = f'"{value[:30]}{"..." if len(value) > 30 else ""}"'
                    else:
                        value_str = str(value)
                    params.append(f"{key}={value_str}")
                
                # combine action name and parameters
                action_str = f"{action_name}({', '.join(params)})"
                action_sequence.append(action_str)
                
            except json.JSONDecodeError:
                # if the action input isn't valid JSON, use it as is
                action_sequence.append(f"{action_name}({action_input_str})")
    
    return action_sequence


def format_trajectory_for_json(action_sequence, intent_name, customer_id, final_answer=""):
    """
    formats the action sequence into the specific JSON structure required.
    
    Args:
        action_sequence: List of action strings
        intent_name: The name of the intent
        customer_id: The ID of the customer
        final_answer: The final answer from the agent
        
    Returns:
        A dictionary formatted for JSON output
    """
    # extract tool names and inputs from the action sequence
    trajectory = []
    for action in action_sequence:
        # parse the action string to extract tool name and inputs
        if '(' in action and ')' in action:
            tool_name = action.split('(')[0].strip()
            
            # handle the case where the tool name is "Finish"
            if tool_name.lower() == "finish":
                continue  
                
            # parse parameters if any
            input_str = action.split('(', 1)[1].rsplit(')', 1)[0]
            tool_input = {}
            
            # parse input parameters
            if input_str:
                params = input_str.split(',')
                for param in params:
                    if '=' in param:
                        key, value = param.split('=', 1)
                        key = key.strip()
                        value = value.strip()
                        
                        # remove quotes from string values
                        if value.startswith('"') and value.endswith('"'):
                            value = value[1:-1]
                            # remove any truncation markers
                            if "..." in value:
                                value = value.split("...")[0]
                        # try to convert to appropriate type
                        elif value.lower() == 'true':
                            value = True
                        elif value.lower() == 'false':
                            value = False
                        elif value.isdigit():
                            value = int(value)
                        
                        tool_input[key] = value
            
            trajectory.append({
                "tool_name": tool_name,
                "tool_input": tool_input
            })
    
    # create the full output structure with "trajectories" and include customer_id
    output = {
        "customer_id": customer_id,
        "agent_sequence": intent_name,
        "trajectories": {
            "google": [trajectory]
        }
    }
    
    return output


def save_trajectory_to_file(trajectory_data, intent_name, routine_type, model_name=None):
    """
    Saves the trajectory data to a file in the specified format.
    
    Args:
        trajectory_data: The formatted trajectory data
        intent_name: The name of the intent
        routine_type: The type of routine ('nlp' or 'json')
        model_name: Optional. The name of the model used
    """
    # determine output directory
    output_dir = pathlib.Path(f"../evaluation_tree/intent/{intent_name}/output")
    
    # create directories if they don't exist
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # determine filename based on routine type and model (if provided)
    if model_name:
        # handle OpenRouter models (provider/model format)
        if '/' in model_name:
            # extract provider and model name
            provider, model_type = model_name.split('/', 1)
            # remove any version tags
            if ':' in model_type:
                model_type = model_type.split(':', 1)[0]
            simple_model_name = f"{provider}-{model_type}"
        else:
            # handle existing OpenAI and Claude models
            simple_model_name = model_name.split('-')[0]
            if len(model_name.split('-')) > 1:
                # for claude models, include the model type (opus/sonnet/haiku)
                if simple_model_name == "claude":
                    version_number = model_name.split('-')[1]
                    model_type = model_name.split('-')[2].split('-')[0]
                    simple_model_name = f"{simple_model_name}-{version_number}-{model_type}"
        
        filename = f"{routine_type}_{simple_model_name}.json"
    else:
        # original naming format for backward compatibility
        filename = f"{routine_type}.json"
        
    output_file = output_dir / filename
    
    # check if file exists and load existing data
    existing_data = []
    if output_file.exists():
        try:
            with open(output_file, 'r') as f:
                existing_data = json.load(f)
                if not isinstance(existing_data, list):
                    # convert to list if it's not already
                    existing_data = [existing_data]
        except json.JSONDecodeError:
            # if file exists but is not valid JSON, start with empty list
            existing_data = []
    
    # add the new trajectory data
    existing_data.append(trajectory_data)
    
    # save the combined trajectory data to the file
    with open(output_file, 'w') as f:
        json.dump(existing_data, f, indent=2)
    
    print(f"\nTrajectory saved to {output_file}")


def save_time_to_file(elapsed_time, intent_name, routine_type, model_name, customer_id):
    """
    Saves the execution time to a JSON file, with customer IDs as keys.
    
    Args:
        elapsed_time: The execution time in seconds
        intent_name: The name of the intent
        routine_type: The type of routine ('nlp' or 'json')
        model_name: The name of the model used
        customer_id: The ID of the customer
    """
    # handle OpenRouter models (provider/model format)
    if '/' in model_name:
        # extract provider and model name
        provider, model_type = model_name.split('/', 1)
        # remove any version tags
        if ':' in model_type:
            model_type = model_type.split(':', 1)[0]
        simple_model_name = f"{provider}-{model_type}"
    else:
        # handle existing OpenAI and Claude models
        simple_model_name = model_name.split('-')[0]
        if len(model_name.split('-')) > 1:
            # For claude models, include the model type (opus/sonnet/haiku)
            if simple_model_name == "claude":
                version_number = model_name.split('-')[1]
                model_type = model_name.split('-')[2].split('-')[0]
                simple_model_name = f"{simple_model_name}-{version_number}-{model_type}"
    
    # Determine output directory and filename
    output_dir = pathlib.Path(f"../evaluation_tree/intent/{intent_name}/time_taken")
    
    # Create directories if they don't exist
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # determine filename based on routine type and model
    filename = f"dfs_{routine_type}_{simple_model_name}_times.json"
    output_file = output_dir / filename
    
    # load existing data if file exists
    existing_data = {}
    if output_file.exists():
        try:
            with open(output_file, 'r') as f:
                existing_data = json.load(f)
        except json.JSONDecodeError:
            existing_data = {}
    
    # update the data with new execution time
    existing_data[str(customer_id)] = elapsed_time
    
    # save the updated data to the file
    with open(output_file, 'w') as f:
        json.dump(existing_data, f, indent=2)
    
    print(f"\nExecution time saved to {output_file} for customer {customer_id}: {elapsed_time:.3f} seconds")


def extract_function_names_only(action_sequence):
    """
    Extracts only the function names from the action sequence, excluding "Finish".
    
    Args:
        action_sequence: List of action strings
        
    Returns:
        List of function names without parameters, excluding "Finish"
    """
    function_names = []
    for action in action_sequence:
        if '(' in action:
            function_name = action.split('(')[0].strip()
            # Only add the function name if it's not "Finish"
            if function_name.lower() != "finish":
                function_names.append(function_name)
    
    return function_names


def create_empty_trajectory(intent_name, customer_id):
    """
    Creates an empty trajectory structure for a customer when DFS fails to generate a valid trajectory.
    
    Args:
        intent_name: The name of the intent
        customer_id: The ID of the customer
        
    Returns:
        A dictionary with an empty trajectory structure
    """
    return {
        "customer_id": customer_id,
        "agent_sequence": intent_name,
        "trajectories": {
            "google": [[]]  # Empty trajectory list
        }
    }


def process_customer(customer_data, args, llm):
    """
    Process a single customer using DFS.
    
    Args:
        customer_data: The customer data
        args: Command line arguments
        llm: The language model instance
        
    Returns:
        Formatted trajectory and function names
    """
    try:
        # get customer ID (different fields possible)
        customer_id = customer_data.get('customerId') or customer_data.get('customer_id')
        
        debug_print(0, f"Starting to process customer: {customer_id}")
        logger.debug(f"Starting to process customer: {customer_id}")
        
        print(f"Processing customer: {customer_id}")
        
        # check if customer ID already exists in output files
        output_dir = pathlib.Path(f"../evaluation_tree/intent/{args.intent}/output")
        
        # skip processing if output directory exists
        if output_dir.exists():
            # get model name for the output file name
            if args.model:
                # handle OpenRouter models (provider/model format)
                if '/' in args.model:
                    # extract provider and model name
                    provider, model_type = args.model.split('/', 1)
                    # remove any version tags
                    if ':' in model_type:
                        model_type = model_type.split(':', 1)[0]
                    simple_model_name = f"{provider}-{model_type}"
                else:
                    # handle existing OpenAI and Claude models
                    simple_model_name = args.model.split('-')[0]
                    if len(args.model.split('-')) > 1:
                        # for claude models, include the model type (opus/sonnet/haiku)
                        if simple_model_name == "claude":
                            version_number = args.model.split('-')[1]
                            model_type = args.model.split('-')[2].split('-')[0]
                            simple_model_name = f"{simple_model_name}-{version_number}-{model_type}"
                
                filename = f"{args.routine_type}_{simple_model_name}.json"
            else:
                # original naming format for backward compatibility
                filename = f"{args.routine_type}.json"
            
            output_file = output_dir / filename
            
            # check if file exists
            if output_file.exists():
                try:
                    with open(output_file, 'r') as f:
                        existing_data = json.load(f)
                        
                    # ensure existing_data is a list
                    if not isinstance(existing_data, list):
                        existing_data = [existing_data]
                    
                    # check if customer ID exists in the file
                    for entry in existing_data:
                        if entry.get('customer_id') == customer_id:
                            debug_print(0, f"Customer {customer_id} already exists in output file. Skipping.")
                            logger.debug(f"Customer {customer_id} already exists in output file. Skipping.")
                            print(f"Customer {customer_id} already exists in output file. Skipping.")
                            return None, None
                except Exception as e:
                    debug_print(0, f"Error checking existing output: {str(e)}")
                    logger.error(f"Error checking existing output: {str(e)}")

        # initialize environment for this customer
        env = CustomEnv(intent_name=args.intent, routine_type=args.routine_type)
        env.customer_data = customer_data
        env._setup_task_descriptions()
        
        debug_print(0, f"Environment initialized for customer {customer_id}")
        logger.debug(f"Environment initialized for customer {customer_id}")
        
        chain = DFS_tree_search(
            llm=llm,
            io_func=env,
            process_id=0,
            callbacks=None
        )

        start_time = time.time()
        
        debug_print(0, f"Starting DFS search for customer {customer_id}")
        logger.debug(f"Starting DFS search for customer {customer_id}")
        
        result = chain.start(
            single_chain_max_step=args.max_steps,
            tree_beam_size=args.beam_size,
            max_query_count=200,
            answer=1,
            with_filter=True
        )
        debug_print(result, f"result from the tree")
        logger.debug(f"result from the tree")

        if result is None:
            debug_print(0, f"WARNING: No result returned from DFS search for customer {customer_id}")
            logger.debug(f"WARNING: No result returned from DFS search for customer {customer_id}")
            print(f"Warning: No result returned from DFS search for customer {customer_id}")
            
            end_time = time.time()
            elapsed_time = end_time - start_time
            
            save_time_to_file(elapsed_time, args.intent, args.routine_type, args.model, customer_id)
            
            return None, None
        
        end_time = time.time()
        elapsed_time = end_time - start_time
        
        debug_print(0, f"DFS search completed for customer {customer_id} in {elapsed_time:.3f} seconds")
        logger.debug(f"DFS search completed for customer {customer_id} in {elapsed_time:.3f} seconds")
        
        # process and output results
        traj = chain.to_json(answer=False, process=True)
        if traj is None:
            debug_print(0, f"WARNING: No trajectory generated for customer {customer_id}")
            logger.debug(f"WARNING: No trajectory generated for customer {customer_id}")
            print(f"Warning: No trajectory generated for customer {customer_id}")
            
            # save the execution time to a file
            save_time_to_file(elapsed_time, args.intent, args.routine_type, args.model, customer_id)
            
            return None, None
            
        print(f"Execution time: {elapsed_time:.3f} seconds")
        print("Final answer:", traj.get("answer_generation", {}).get("final_answer", "No final answer"))
        
        # extract the action sequence
        action_sequence = extract_action_sequence(traj.get('compare_candidates', []))
        if not action_sequence:
            debug_print(0, f"WARNING: No action sequence generated for customer {customer_id}")
            logger.debug(f"WARNING: No action sequence generated for customer {customer_id}")
            print(f"Warning: No action sequence generated for customer {customer_id}")
            
            # save the execution time to a file
            save_time_to_file(elapsed_time, args.intent, args.routine_type, args.model, customer_id)
            
            return None, None
            
        debug_print(0, f"Generated action sequence for customer {customer_id}: {action_sequence}")
        logger.debug(f"Generated action sequence for customer {customer_id}: {action_sequence}")
        
        print('Action sequence:')
        for i, action in enumerate(action_sequence):
            print(f"{i+1}. {action}")
        
        # extract function names only sequence
        function_names = extract_function_names_only(action_sequence)
        debug_print(0, f"Extracted function names for customer {customer_id}: {function_names}")
        logger.debug(f"Extracted function names for customer {customer_id}: {function_names}")
        
        print('Function names sequence:')
        for i, function_name in enumerate(function_names):
            print(f"{i+1}. {function_name}")
        
        # format the trajectory for JSON output with customer ID
        formatted_trajectory = format_trajectory_for_json(
            action_sequence, 
            args.intent,
            customer_id,
            traj.get("answer_generation", {}).get("final_answer", "")
        )
        
        debug_print(0, f"Formatted trajectory for customer {customer_id}")
        logger.debug(f"Formatted trajectory for customer {customer_id}")
        
        # save the trajectory to the appropriate file with model name
        save_trajectory_to_file(formatted_trajectory, args.intent, args.routine_type, args.model)
        
        # save the execution time to a file
        save_time_to_file(elapsed_time, args.intent, args.routine_type, args.model, customer_id)
        
        debug_print(0, f"Successfully completed processing for customer {customer_id}")
        logger.debug(f"Successfully completed processing for customer {customer_id}")
        
        return formatted_trajectory, function_names
        
    except Exception as e:
        debug_print(0, f"Error processing customer {customer_id}: {str(e)}")
        logger.error(f"Error processing customer {customer_id}: {str(e)}")
        print(f"Error processing customer {customer_id}: {str(e)}")
        import traceback
        traceback.print_exc()
        return None, None


def main():
    # parse command line arguments
    parser = argparse.ArgumentParser(description='Run DFS with a specific intent')
    parser.add_argument('--intent', type=str, default='book_flight', 
                        help='The intent name (folder name in the intent directory)')
    parser.add_argument('--routine_type', type=str, default='nlp', choices=['nlp', 'json'],
                        help='Type of routine to use (nlp or json)')
    parser.add_argument('--model', type=str, default='gpt-4o',
                        choices=[
                            # OpenAI models
                            'gpt-4o',
                            'gpt-4.1-2025-04-14',
                            # Claude models
                            'claude-3-opus-20240229', 
                            'claude-3-sonnet-20240229', 
                            'claude-3-haiku-20240307',
                            'claude-3-5-sonnet-20240620',
                            'claude-3-7-sonnet-20250219',
                            # OpenRouter models
                            'mistralai/mistral-7b-instruct',
                            'google/gemini-2.0-flash-001',
                            'meta-llama/llama-4-maverick',
                            'anthropic/claude-3.7-sonnet',
                            'deepseek/deepseek-chat-v3-0324',
                            'openai/gpt-4.1'
                        ],
                        help='Model to use (OpenAI, Claude, or OpenRouter models)')
    parser.add_argument('--max_steps', type=int, default=15,
                        help='Maximum steps in a reasoning chain')
    parser.add_argument('--beam_size', type=int, default=2,
                        help='Beam size for tree search')
    parser.add_argument('--openai_key', type=str, default=None,
                        help='OpenAI API key (overrides OPENAI_API_KEY environment variable)')
    parser.add_argument('--claude_key', type=str, default=None,
                        help='Claude API key (overrides ANTHROPIC_API_KEY environment variable)')
    parser.add_argument('--openrouter_key', type=str, default=None,
                        help='OpenRouter API key (overrides OPENROUTER_API_KEY environment variable)')
    parser.add_argument('--debug', action='store_true',
                        help='Enable debug output for API calls')
    parser.add_argument('--start_idx', type=int, default=0,
                        help='Starting index for customer processing (for batch processing)')
    parser.add_argument('--end_idx', type=int, default=None,
                        help='Ending index for customer processing (for batch processing)')
    
    args = parser.parse_args()
    
    # set debug flag if requested
    if args.debug:
        os.environ["DEBUG_CLAUDE"] = "True"
        # import and modify the DEBUG variable from chatgpt_function_model
        import tree_algo.Model.chatgpt_function_model as chatgpt_function_model
        chatgpt_function_model.DEBUG = True
        
        debug_print(0, "Debug mode enabled")
        logger.debug("Debug mode enabled")
        
        # set up a timestamped log file for each run
        timestamp = time.strftime("%Y%m%d-%H%M%S")
        intent_log_dir = os.path.join("..", "evaluation_tree", "intent", args.intent, "logs")
        os.makedirs(intent_log_dir, exist_ok=True)
        log_filename = f"{intent_log_dir}/run_{args.model.replace('/', '-')}_{args.routine_type}_{timestamp}.log"
        
        # update the log file location
        chatgpt_function_model.LOG_FILE = log_filename
        file_handler = chatgpt_function_model.file_handler
        file_handler.close()
        new_file_handler = logging.FileHandler(log_filename, mode='a')
        new_file_handler.setFormatter(chatgpt_function_model.log_formatter)
        chatgpt_function_model.logger.removeHandler(file_handler)
        chatgpt_function_model.logger.addHandler(new_file_handler)
        chatgpt_function_model.file_handler = new_file_handler
        
        debug_print(0, f"Debug logs will be saved to: {log_filename}")
        logger.debug(f"Debug logs will be saved to: {log_filename}")
        print(f"Debug logs will be saved to: {log_filename}")
    
    # for Claude API, set version env var if needed
    if "claude" in args.model.lower() and "/" not in args.model:
        os.environ["ANTHROPIC_API_VERSION"] = "2023-06-01"
        debug_print(0, "Using Claude API with version 2023-06-01")
        logger.debug("Using Claude API with version 2023-06-01")
    
    # get API keys from arguments or environment variables
    openai_key = args.openai_key or os.environ.get("OPENAI_API_KEY")
    claude_key = args.claude_key or os.environ.get("ANTHROPIC_API_KEY")
    openrouter_key = args.openrouter_key or os.environ.get("OPENROUTER_API_KEY")
    
    # check if we have the required API key for the chosen model
    is_claude_model = "claude" in args.model.lower() and "/" not in args.model
    is_openrouter_model = "/" in args.model
    
    if is_claude_model and not claude_key:
        debug_print(0, f"Error: Claude API key is required for {args.model}")
        logger.error(f"Error: Claude API key is required for {args.model}")
        print(f"Error: Claude API key is required for {args.model}. Set the ANTHROPIC_API_KEY environment variable or use --claude_key.")
        return
    
    if not is_claude_model and not is_openrouter_model and not openai_key:
        debug_print(0, f"Error: OpenAI API key is required for {args.model}")
        logger.error(f"Error: OpenAI API key is required for {args.model}")
        print(f"Error: OpenAI API key is required for {args.model}. Set the OPENAI_API_KEY environment variable or use --openai_key.")
        return
        
    if is_openrouter_model and not openrouter_key:
        debug_print(0, f"Error: OpenRouter API key is required for {args.model}")
        logger.error(f"Error: OpenRouter API key is required for {args.model}")
        print(f"Error: OpenRouter API key is required for {args.model}. Set the OPENROUTER_API_KEY environment variable or use --openrouter_key.")
        return
    
    # Initialize the LLM
    debug_print(0, f"Initializing LLM with model: {args.model}")
    logger.debug(f"Initializing LLM with model: {args.model}")
    
    llm = ChatGPTFunction(
        model=args.model, 
        openai_key=openai_key,
        claude_key=claude_key,
        openrouter_key=openrouter_key
    )
    
    # Load customer data from file
    customer_data_path = pathlib.Path(f"../evaluation_tree/intent/{args.intent}/data/customer.json")
    if not customer_data_path.exists():
        debug_print(0, f"Error: Customer data file not found at {customer_data_path}")
        logger.error(f"Error: Customer data file not found at {customer_data_path}")
        print(f"Error: Customer data file not found at {customer_data_path}")
        return
    
    try:
        with open(customer_data_path, 'r') as f:
            customer_data = json.load(f)
            
        # Ensure customer_data is a list
        if not isinstance(customer_data, list):
            customer_data = [customer_data]
            
        # Apply start and end indices if provided
        start_idx = args.start_idx
        end_idx = args.end_idx if args.end_idx is not None else len(customer_data)
        customer_data_to_process = customer_data[start_idx:end_idx]
        
        debug_print(0, f"Processing intent: {args.intent} with {args.routine_type} routine")
        debug_print(0, f"Processing customers {start_idx} to {end_idx-1} (total: {len(customer_data_to_process)})")
        logger.debug(f"Processing intent: {args.intent} with {args.routine_type} routine")
        logger.debug(f"Processing customers {start_idx} to {end_idx-1} (total: {len(customer_data_to_process)})")
        
        print(f"\nProcessing intent: {args.intent} with {args.routine_type} routine")
        print(f"Processing customers {start_idx} to {end_idx-1} (total: {len(customer_data_to_process)})")
        
        # Process each customer with progress bar
        all_trajectories = []
        for customer in tqdm(customer_data_to_process, desc="Processing customers"):
            customer_id = customer.get('customerId') or customer.get('customer_id')
            debug_print(0, f"Starting new user {customer_id}")
            logger.debug(f"Starting new user {customer_id}")
            
            print('-'*100, f'NEW USER {customer_id}')
            
            formatted_trajectory, function_names = process_customer(customer, args, llm)
            if formatted_trajectory is not None:
                debug_print(0, f"Successfully generated trajectory for customer {customer_id}")
                logger.debug(f"Successfully generated trajectory for customer {customer_id}")
                print(formatted_trajectory)
                all_trajectories.append(formatted_trajectory)
            else:
                debug_print(0, f"Warning: No trajectory generated for customer {customer_id}")
                logger.debug(f"Warning: No trajectory generated for customer {customer_id}")
                print(f"Warning: No trajectory generated for customer {customer_id}")
                
                # Create and save an empty trajectory
                empty_trajectory = create_empty_trajectory(args.intent, customer_id)
                save_trajectory_to_file(empty_trajectory, args.intent, args.routine_type, args.model)
                debug_print(0, f"Saved empty trajectory for customer {customer_id}")
                logger.debug(f"Saved empty trajectory for customer {customer_id}")
                print(f"Saved empty trajectory for customer {customer_id}")
                all_trajectories.append(empty_trajectory)
            
            time.sleep(0.5)  # Wait for 0.5 seconds
            debug_print(0, f"Completed processing for user {customer_id}")
            logger.debug(f"Completed processing for user {customer_id}")
            print('-'*100, f'COMPLETED USER {customer_id}')
            print('\n')
    
    except json.JSONDecodeError:
        debug_print(0, f"Error: Unable to parse customer data file at {customer_data_path}")
        logger.error(f"Error: Unable to parse customer data file at {customer_data_path}")
        print(f"Error: Unable to parse customer data file at {customer_data_path}")
    except Exception as e:
        debug_print(0, f"Error processing customers: {str(e)}")
        logger.error(f"Error processing customers: {str(e)}")
        print(f"Error processing customers: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

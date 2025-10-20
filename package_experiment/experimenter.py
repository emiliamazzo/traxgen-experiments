import sys
import os
import importlib
import argparse
from datetime import datetime
from traxgen import generate_trajectories

# Add parent directory to path
sys.path.append(os.path.abspath('..')) 

def main(complexity):
    """
    Main function to generate ground truth trajectories for customers based on routine complexity.

    Parameters:
    -----------
    complexity : str
        The complexity level of the routine, used to determine which routine data module
        to import (e.g., 'simple', 'intermediate', 'complex').

    Workflow:
    ---------
    1. Dynamically import a module named `package_experiment.<complexity>_routine_data`.
    2. Extract the necessary parameters from the module, including:
        - customer data and routine definitions
        - output format, visualization options, and file paths
    3. Generate trajectory data using `generate_trajectories`.
    4. Measure and print time taken for the generation process.
    5. Save:
        - total time taken
        - average time per user
      to separate log files.
    """
    # create the module name based on the complexity
    module_name = f"package_experiment.{complexity}_routine_data"
    
    # import module
    routine_module = importlib.import_module(module_name)

    # get necessary variables from the loaded module
    customer_data = routine_module.customer_data
    routine_data = routine_module.routine_data
    return_format = getattr(routine_module, 'return_format', 'data_and_trajectory') 
    base_path = routine_module.output_path
    traj_path = os.path.join(base_path, routine_module.traj_file)
    time_path = os.path.join(base_path, routine_module.time_file)
    avg_path = os.path.join(base_path, routine_module.avg_time_file)
    
    num_users = routine_module.total_number
    unique_identifier = getattr(routine_module, 'unique_identifier', 'customer_id')  # default 'customer_id'
    style = getattr(routine_module, 'style', ['google'])  # default 'google'
    visualize = getattr(routine_module, 'visualize', False)  # default False

    # track time taken
    start = datetime.now()
    output = generate_trajectories(
        customer_data=customer_data,
        routine_data=routine_data,
        id_field=unique_identifier,  
        trajectory_format=style,
        output_path = traj_path,
        output_mode = return_format,
        enable_visualization=visualize,
    )
    end = datetime.now()

    # time taken calculation
    time_taken = (end - start).total_seconds()
    print(f"Generation took {time_taken:.3f} seconds")

    with open(time_path, "w") as f:
        f.write(f"{time_taken:.3f}")

    ### avg time per user
    avg_time = time_taken / num_users
    
    with open(avg_path, "w") as f:
        f.write(f"{avg_time:.8f}")    

if __name__ == "__main__":
    # CLI argument parser
    parser = argparse.ArgumentParser()
    parser.add_argument("--complexity", required=True, help="Routine complexity (e.g., simple, moderate, complex)")
    args = parser.parse_args()
    main(args.complexity)

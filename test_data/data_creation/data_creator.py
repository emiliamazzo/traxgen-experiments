import sys
import os
import json
import importlib
import argparse
from traxgen import generate_user_profiles

# Add parent directory to path
sys.path.append(os.path.abspath('..')) 

def main(complexity):
    """
    Main function to generate user profiles based on the specified routine complexity.

    Parameters:
    -----------
    complexity : str
        The complexity level of the routine. Used to dynamically import the corresponding
        data module (e.g., 'simple', 'intermediate', 'complex') from `<complexity>_routine_data.py`.

    Workflow:
    ---------
    1. Dynamically imports the routine module corresponding to the complexity.
    2. Retrieves required fields, field distributions (template), and sample size from the module.
    3. Calls `generate_user_profiles` from the `traxgen` library to create synthetic profiles.
    4. Writes the generated profiles to a file named `customer_data/<complexity>_routine.json`.
    """
    module_name = f"{complexity}_routine_data"
    routine_module = importlib.import_module(module_name)

    required_fields = routine_module.required_fields
    template = routine_module.template
    num_samples = routine_module.num_samples

    profile = generate_user_profiles(
        fields = required_fields,
        field_distributions = template,
        write_to_file=True,
        output_path=f"customer_data/{complexity}_routine.json"
    )

if __name__ == "__main__":
    # CLI for routine complexity
    parser = argparse.ArgumentParser()
    parser.add_argument("--complexity", required=True, help="Routine complexity (e.g., simple, moderate, complex)")
    args = parser.parse_args()
    main(args.complexity)

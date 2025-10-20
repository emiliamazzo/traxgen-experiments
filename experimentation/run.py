import argparse
import os
from dotenv import load_dotenv

from utils import experiment_runner 

def main():
    """
    Entry point for running a single experiment with specified parameters.

    This function:
    - Loads the OpenRouter API key from a `.env` file.
    - Parses command-line arguments to configure the experiment:
        --complexity : str (required), e.g., "simple", "intermediate", "complex"
        --format     : str (default: "json"), workflow format ("json" or "py")
        --model      : str (default: "mistral"), model name to use
        --prompt     : str (default: "react"), prompt type ("react", "vanilla", etc.)
    - Validates presence of the API key.
    - Calls `experiment_runner()` with the specified arguments to execute the experiment.

    Raises:
    -------
    ValueError
        If the API key is not found in the environment.
    """
    load_dotenv()
    api_key = os.getenv("OPENROUTER_API_KEY")
    if api_key is None:
        raise ValueError("API key not set in .env file")

    parser = argparse.ArgumentParser(description="Run experiment with specified complexity.")
    parser.add_argument("--complexity", type=str, help="Complexity level to run (e.g., simple, intermediate, complex)")
    parser.add_argument("--format", type=str, default="json", help="Workflow format (default: json)")
    parser.add_argument("--model", type=str, default="mistral", help="Model to use")
    parser.add_argument("--prompt", type=str, default="react", help="Prompt type to use (e.g., react, vanilla)")


    args = parser.parse_args()

    # Run experiment
    experiment_runner(complexity=args.complexity, api_key = api_key, workflow_format=args.format, model_name=args.model, prompt= args.prompt)

if __name__ == "__main__":
    main()

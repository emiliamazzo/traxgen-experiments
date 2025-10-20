import os
from dotenv import load_dotenv
import subprocess
from utils import MODEL_MAP

def run_all_experiments():
    """
    Runs a batch of experiments across different routine complexities, file formats, and models.

    This function:
    - Loads the OpenRouter API key from a `.env` file.
    - Iterates over predefined combinations of:
        - Routine complexity levels (`simple`, `intermediate`, `complex`)
        - Output formats (`py`, `json`)
        - Supported models (`sonnet`, optionally `llama4`)
    - Uses a fixed prompt style (`react-few-shot`)
    - Invokes the `run.py` script as a subprocess for each configuration.

    Raises:
    -------
    ValueError
        If the `OPENROUTER_API_KEY` environment variable is not set.

    Output:
    -------
    Prints progress and error messages for each experiment run.
    At the end, confirms completion of all experiments.
    """
    load_dotenv()
    
    # check if API key is available
    api_key = os.getenv("OPENROUTER_API_KEY")
    if api_key is None:
        raise ValueError("API key not set in .env file")
    
    # parameters to iterate through
    complexities = ["simple", "intermediate", "complex"]
    formats = ["py", "json"]
    # models = ["llama4", "sonnet"]  # Only run for llama4 and sonnet
    models = ["sonnet"]
    prompt = "react-few-shot" 
    
    print(f"Starting experiments for llama4 and sonnet with {prompt} prompt")
    print(f"Models: {models}")
    print(f"Complexities: {complexities}")
    print(f"Formats: {formats}")
    
    # Loop through all combinations
    for complexity in complexities:
        for fmt in formats:
            for model in models:
                print(f"\n{'='*80}")
                print(f"Running experiment for:\n- Complexity: {complexity}\n- Format: {fmt}\n- Model: {model}\n- Prompt: {prompt}")
                print(f"{'='*80}\n")
                
                # Construct and run the command
                cmd = ["python", "run.py", 
                       "--complexity", complexity,
                       "--format", fmt,
                       "--model", model,
                       "--prompt", prompt]
                
                try:
                    subprocess.run(cmd, check=True)
                    print(f"Completed experiment for {complexity}/{fmt}/{model}")
                except subprocess.CalledProcessError as e:
                    print(f"Error running experiment for {complexity}/{fmt}/{model}: {e}")
                    
    print("\nAll experiments completed!")

if __name__ == "__main__":
    run_all_experiments() 
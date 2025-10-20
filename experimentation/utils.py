from dotenv import load_dotenv
import os
from openai import OpenAI
from typing import Any, List, Dict, Tuple
import json
import importlib.util
from prompts import react_prompt, vanilla_prompt, react_complex, react_few_shot_prompt
from llm_utils import call_open_source_models
from tqdm import tqdm
from collections import defaultdict
from pathlib import Path
import re
from examples import simple_example, intermediate_example, complex_example, multiple_agents_example

##constants

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / ".." / "test_data"
CUSTOMER_DATA_DIR = DATA_DIR / "customer_data"
WORKFLOWS_DIR = DATA_DIR / "workflows"

OUTPUT_DIR = BASE_DIR / ".." / "vanilla"
# TRAJECTORIES_DIR = OUTPUT_DIR / "trajectories"
TRAJECTORIES_DIR = OUTPUT_DIR 
TIME_DIR = OUTPUT_DIR / "time_taken"

MODEL_MAP = {
    'mistral':  'mistralai/mistral-7b-instruct:free',
    'gemini': 'google/gemini-2.0-flash-001',
    'llama4':   'meta-llama/llama-4-maverick',
    'sonnet':   'anthropic/claude-3.7-sonnet',
    'deepseek': 'deepseek/deepseek-chat-v3-0324:free',
    'gpt4.1':   'openai/gpt-4.1'
}

PROMPT_MAP = {
        "react": react_prompt,
        "react-complex": react_complex,
        "vanilla": vanilla_prompt,
        "react-few-shot": react_few_shot_prompt
    }


##helpers

def load_json(file_path: str):
    """
    Load JSON data from a file if it exists, otherwise return an empty list.
    
    Args:
        file_path: Path to the JSON file.
        
    Returns:
        The parsed JSON data if the file exists and is valid JSON; otherwise, an empty list.
    """
    if os.path.exists(file_path):
        with open(file_path, 'r') as f:
            return json.load(f)
    return []

def save_json(file_path: str, data: Any):
    """
    Save Python data to a JSON file, creating directories as needed.
    
    Args:
        file_path: Path where the JSON file should be saved.
        data: Python data (e.g., dict or list) to serialize as JSON.
        
    Returns:
        None. Writes data to the specified file in JSON format.
    """
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=4)

def select_examples(complexity: str, agent_sequence: List[str]) -> str:
    """
    Dynamically select appropriate examples based on complexity level and agent sequence length.
    
    Args:
        complexity: "simple", "intermediate", or "complex" routine
        agent_sequence: List of agent names in the sequence
        
    Returns:
        String containing formatted examples appropriate for the scenario
    """
    # If there's more than one agent in the sequence, only use the multi-agent example
    if len(agent_sequence) > 1:
        return multiple_agents_example
    
    # Otherwise, select based on complexity
    if complexity == "simple":
        return simple_example
    elif complexity == "intermediate":
        return intermediate_example
    elif complexity == "complex":
        return complex_example
    
    # Default to simple if no match (shouldn't happen)
    return simple_example

##loading data
def load_customer_data() -> dict:
    """
    Load customer data files for all three complexity levels (simple, intermediate, complex).
    
    Looks for JSON files named "simple_routine.json", "intermediate_routine.json", and 
    "complex_routine.json" under the `CUSTOMER_DATA_DIR`. If a file exists, its content
    is loaded via `load_json` and stored in the output dictionary with the filename as key.
    
    Returns:
        A dictionary mapping each routine filename (e.g., "simple_routine.json") to its parsed content.
        If a file does not exist, it is skipped.
    """
    out = {}
    for fn in ["complex_routine.json", "intermediate_routine.json", "simple_routine.json"]:
        p = CUSTOMER_DATA_DIR / fn
        if p.exists():
            out[fn] = load_json(p)
    return out

def load_workflows(complexity: str, fmt: str) -> dict:
    """
    Load workflow routines for a given complexity and file format.
    
    Args:
        complexity: Subdirectory name under `WORKFLOWS_DIR` (e.g., "simple", "intermediate", "complex").
        fmt: File extension to look for under the complexity directory; expected to be "json" or "py".
        
    Returns:
        A dictionary mapping each workflow file's stem (filename without extension) to its content:
        - If `fmt` is "json", loads and returns the parsed JSON.
        - Otherwise (e.g., "py"), reads and returns the file's raw text.
    """
    routedir = WORKFLOWS_DIR / complexity
    out = {}
    for p in routedir.glob(f"*.{fmt}"):
        key = p.stem
        if fmt == "json":
            out[key] = load_json(p)
        else:
            out[key] = p.read_text()
    return out


def append_or_update(entries: list, customer_id: str, agent_sequence: list, model_name: str, data_type: str, model_entry: dict):
    """
    Append a new entry or update an existing entry in a list based on customer ID and agent sequence.
    
    If the (customer_id, agent_sequence) tuple is not yet present in `entries`, this function
    appends a new dictionary with those keys and nests `model_entry` under `model_name → data_type`.
    If the key already exists, it adds or updates the nested entry under the existing dictionary.
    
    Args:
        entries: List of existing entries (each entry is a dict).
        customer_id: Unique identifier for the customer.
        agent_sequence: List of agent names representing the sequence.
        model_name: Name of the model (used as a top-level key in the nested entry).
        data_type: Either "raw" or "clean", or any descriptor for the type of data.
        model_entry: A dictionary representing the data payload for the given model and data_type.
        
    Returns:
        None. Modifies `entries` in place.
    """
    
    key = (customer_id, tuple(agent_sequence))
    entry_map = {
        (e["customer_id"], tuple(e["agent_sequence"])): e
        for e in entries
    }

    if key not in entry_map:
        # first time seeing this (customer, seq)
        entries.append({
            "customer_id": customer_id,
            "agent_sequence": agent_sequence,
            model_name: {
                data_type: model_entry
            }
        })
    else:
        ent = entry_map[key]
        if model_name not in ent:
            ent[model_name] = { data_type: model_entry }
        else:
            ent[model_name][data_type] = model_entry

def _deep_merge_counts(old: dict, new: dict) -> dict:
    """
    Deeply merge two nested dictionaries of counts, summing counts at the deepest level.
    
    This function is intended to merge structures of the form:
    {
      model_name: {
        prompt_name: {
          fmt: {
            sequence_id: count
          }
        }
      }
    }
    For any matching keys at each level, the counts are summed. Non-overlapping keys are simply added.
    
    Args:
        old: Existing nested dictionary of counts (will be modified in place).
        new: Incoming nested dictionary of counts to merge into `old`.
        
    Returns:
        The merged dictionary (same object as `old` after modification).
    """
    for model, prompts in new.items():
        if model not in old or not isinstance(old[model], dict):
            old[model] = {}
        for prompt, fmts in prompts.items():
            if prompt not in old[model] or not isinstance(old[model][prompt], dict):
                old[model][prompt] = {}
            for fmt, seqs in fmts.items():
                if fmt not in old[model][prompt] or not isinstance(old[model][prompt][fmt], dict):
                    old[model][prompt][fmt] = {}
                for seq_id, cnt in seqs.items():
                    old_val = old[model][prompt][fmt].get(seq_id, 0)
                    old[model][prompt][fmt][seq_id] = old_val + cnt
    return old

def clean_json_list(raw: Any) -> Tuple[List[Any], bool]:
    """
    Parse a raw output string or list into a valid JSON list.
    
    Many LLM outputs wrap JSON in markdown-style fences or include extraneous text. This
    function attempts to:
    1) If `raw` is already a list, return it alongside `False` for no extras.
    2) Otherwise, strip triple-backticks (``` or ```json) at the start/end and try parsing.
    3) If full-string parsing fails, extract any `[...]` blocks from `raw` (attempting from last to first),
       parse the first valid JSON array found, and return it. If extra text was outside the array,
       return `True` for the “had_extras” flag.
    4) If no valid JSON can be parsed, return `["incorrect_output_format_returned"]` alongside `True`.
    
    Args:
        raw: The raw output from an LLM call, which may be a list, a JSON string, or a string with
             markdown fences/extraneous text.
    
    Returns:
        A tuple (parsed_list, had_extras), where:
        - parsed_list: A Python list parsed from the JSON content, or ["incorrect_output_format_returned"] if parsing fails.
        - had_extras: A boolean indicating whether there was text outside the JSON array.
    """

    if isinstance(raw, list):
        return raw, False

    text = raw if isinstance(raw, str) else str(raw)
    
    # Remove ```json (or ```) at start, and trailing in case it is in a markdown style
    text = re.sub(r'^```(?:json)?\s*', '', text)
    text = re.sub(r'\s*```$', '', text)


    # 1) try parsing the full string
    try:
        parsed = json.loads(text)
        return parsed, False
    except json.JSONDecodeError:
        pass

    # 2) get any [...] blocks (last first) because sometimes there is extra stuff after [] like 'observation'
    candidates = re.findall(r'\[[\s\S]*?\]', text)
    for candidate in reversed(candidates):
        try:
            parsed = json.loads(candidate)
            had_extras = text.strip() != candidate.strip()
            return parsed, had_extras
        except json.JSONDecodeError:
            continue

    return ["incorrect_output_format_returned"], True


def save_fix_counts(fix_counts: Dict, complexity: str, fix_file: Path):
    """
    Save or update the nested fix-counts dictionary to disk, merging with any existing data.
    
    This function:
    1) Ensures the parent directory for `fix_file` exists.
    2) Loads any existing JSON from `fix_file`, if present.
    3) Converts nested defaultdicts in `fix_counts` into plain dicts.
    4) Merges/overrides per-model, per-prompt, per-format sections in the existing JSON.
    5) Writes the updated structure back to `fix_file` and prints a confirmation message.
    
    Args:
        fix_counts: A nested dictionary (possibly containing defaultdicts) mapping
                    model → prompt → format → sequence_id → count.
        complexity: The complexity level (“simple”, “intermediate”, “complex”), used only for messaging.
        fix_file: Path to the JSON file where fix-counts should be stored.
        
    Returns:
        None. Writes to disk and prints a confirmation.
    """
    # ensure directory
    fix_file.parent.mkdir(parents=True, exist_ok=True)

    # 1) load whatever's on disk already (py, maybe old json)
    if fix_file.exists():
        existing = json.loads(fix_file.read_text())
    else:
        existing = {}

    # 2) convert your nested defaultdicts → plain dict
    def _to_plain(d):
        if isinstance(d, defaultdict):
            return {k: _to_plain(v) for k, v in d.items()}
        return d

    new_plain = _to_plain(fix_counts)

    # 3) override per‐format
    for model, prompts in new_plain.items():
        existing.setdefault(model, {})
        for prompt, fmts in prompts.items():
            existing[model].setdefault(prompt, {})
            for fmt, seqs in fmts.items():
                # replace the entire fmt‐section
                existing[model][prompt][fmt] = seqs

    # 4) write it back
    fix_file.write_text(json.dumps(existing, indent=2))
    print(f"✅ fix_counts overridden for formats and saved to {fix_file}")
    

def experiment_runner(
    complexity: str,
    api_key: str,
    workflow_format: str = 'py',
    model_name: str = "mistral",
    prompt: str = 'react'
):
    """
    Run the end-to-end experiment for a given complexity, format, model, and prompt style.
    
    This function:
      1. Loads customer data for the specified `complexity`.
      2. Loads workflow definitions (.json or .py) for that complexity.
      3. Looks up the model identifier in `MODEL_MAP` using `model_name`.
      4. Prepares directories and paths for raw trajectories, cleaned trajectories, 
         time measurements, usage metrics, and fix-count files.
      5. Iterates over each customer in `customer_data`, constructs the LLM prompt 
         (injecting workflows and user data, optionally including few-shot examples).
      6. Calls the LLM via `call_open_source_models`, capturing raw output, latency, and token usage.
      7. Cleans the LLM output with `clean_json_list`, records “had_extras” flags and updates fix_counts.
      8. Incrementally saves raw trajectories, cleaned trajectories, time metrics, usage metrics, 
         and fix-count data to disk.
      9. Prints progress via `tqdm` and debug information for each customer.
    
    Args:
        complexity: One of "simple", "intermediate", or "complex" – determines which customer dataset and workflows to use.
        api_key: API key string for LLM access (e.g., OpenRouter or Hugging Face).
        workflow_format: Either 'py' or 'json' – files in `WORKFLOWS_DIR/complexity/` should match this extension.
        model_name: Key into `MODEL_MAP` indicating which open-source model to use for inference.
        prompt: Key into `PROMPT_MAP` indicating which prompt template to use ("react", "vanilla", "react-complex", or "react-few-shot").
    
    Returns:
        None. Side effects include writing multiple JSON files (trajectories, times, usage, fix_counts) and printing status messages.
    """

    # load once
    customer_data = load_customer_data()[f"{complexity}_routine.json"]
    workflows     = load_workflows(complexity, workflow_format)
    model_id      = MODEL_MAP[model_name]
    selected      = PROMPT_MAP[prompt]

    # prep paths
    base = TRAJECTORIES_DIR / f"{complexity}_routines" / workflow_format / model_name
    raw_path     = base / "raw_trajectories.json"
    clean_path   = base / "cleaned_trajectories.json"
    fix_file   = base / "fix_counts.json"
    time_file = base / "time_taken.json"
    usage_file = base / "usage.json"
    
    base.mkdir(parents=True, exist_ok=True)
    all_raw   = load_json(raw_path)   or {}
    all_clean = load_json(clean_path) or {}
    all_times = load_json(time_file)  or []
    all_usage = load_json(usage_file) or []
    fix_counts = load_json(fix_file)  or {}

    for user in tqdm(customer_data[:], desc="Processing users"):
        cust_id = user.get("customer_id") or user.get("employee_id")
        seq = user.get("agent_sequence", [])
        seq_id = "_".join(seq) if seq else "unknown_sequence"

        print('-'*100, f"Processing client {cust_id}")

        wf_data = {a: workflows[a] for a in seq if a in workflows}

        if prompt == 'react-few-shot':            
            # Generate dynamic examples based on complexity and agent sequence
            examples = select_examples(complexity, seq)
            
            message = selected.format(
                WORKFLOW  = json.dumps(wf_data, indent=2),
                USER_DATA = json.dumps(user,    indent=2),
                examples = examples
            )
        else:
            wf_data = {a: workflows[a] for a in seq if a in workflows}
            missing = [a for a in seq if a not in workflows]
            if missing:
                print(f"⚠️   customer {cust_id} has no workflow files for agents: {missing}")
            if not wf_data:
                print(f"⚠️   customer {cust_id} → wf_data is empty!  This will always return []")
    
            message = selected.format(
                WORKFLOW  = json.dumps(wf_data, indent=2),
                USER_DATA = json.dumps(user,    indent=2),
            )

        # call and catch any NoneType or other errors
        try:
            out, took, usage = call_open_source_models(
                message, api_key, model=model_id
            )
            print(f"[DEBUG] raw trajectory for customer {cust_id} → {out!r}")
        except Exception as e:
            print(f"\033[91m❌ [ERROR] LLM call for {cust_id} raised {type(e).__name__}: {e}\033[0m")
            out, took, usage = ["incorrect_output_format_returned"], 0.0, {
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "total_tokens": 0
            }
        print('*'*40, 'Answer:')
        print(out)
        if isinstance(out, str) and len(out) > 4300:
            out = out[:4300]
        cleaned_out, had_extras = clean_json_list(out)
        
        
        all_raw[cust_id] = {
            "agent_sequence": seq,
            "trajectory": out
        }
        all_clean[cust_id] = {
            "agent_sequence": seq,
            "trajectory": cleaned_out
        }

        all_times.append(took)
        all_usage.append(usage)

        if had_extras:
            fix_counts[seq_id] = fix_counts.get(seq_id, 0) + 1

        # incremental saves
        save_json(time_file,  all_times)
        save_json(usage_file, all_usage)
        save_json(raw_path, all_raw)
        save_json(clean_path, all_clean)
        save_json(fix_file, fix_counts)

    print("Finished processing all users.")
    

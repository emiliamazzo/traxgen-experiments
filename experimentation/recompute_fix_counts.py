#!/usr/bin/env python3
import json
import re
import sys
from pathlib import Path
from collections import defaultdict
from typing import Any, Tuple, List

def clean_json_list(raw: Any) -> Tuple[List[Any], bool]:
    """
    Attempts to parse a raw input into a list. Handles both valid JSON strings
    and messy text containing embedded JSON arrays.

    Parameters:
    -----------
    raw : Any
        The input to parse, typically a string or already a list.

    Returns:
    --------
    Tuple[List[Any], bool]
        - A list parsed from the input (empty if parsing failed),
        - A boolean indicating whether the returned list was extracted from
          a larger, malformed input (i.e., required a partial fix).
    """
    if isinstance(raw, list):
        return raw, False
    text = raw if isinstance(raw, str) else str(raw)
    # try full parse
    try:
        return json.loads(text), False
    except json.JSONDecodeError:
        pass
    # otherwise extract [...] blocks
    candidates = re.findall(r'\[[\s\S]*?\]', text)
    for cand in reversed(candidates):
        try:
            parsed = json.loads(cand)
            return parsed, text.strip() != cand.strip()
        except json.JSONDecodeError:
            continue
    return [], True

def compute_fix_counts(entries: List[dict]) -> dict:
    """
    Analyzes a list of trajectory entries and counts how many required preliminary "fixes"
    (i.e., partial extractions from malformed JSON) occurred per model/format/sequence.

    Parameters:
    -----------
    entries : List[dict]
        A list of data entries, each containing a customer_id, agent_sequence,
        and model outputs with various formats and trajectories.

    Returns:
    --------
    dict
        A nested dictionary of the form:
        {
            model: {
                format: {
                    agent_sequence_key: fix_count
                }
            }
        }

    Note: this function is not as granular as later processed in evaluation
    """
    fix_counts = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
    for entry in entries:
        seq_key = "_".join(entry.get("agent_sequence", [])) or "unknown_sequence"
        for model, model_block in entry.items():
            if model in ("customer_id", "agent_sequence"):
                continue
            for fmt, fmt_block in model_block.items():
                traj = fmt_block.get("trajectory")
                _, had_extras = clean_json_list(traj)
                if had_extras:
                    fix_counts[model][fmt][seq_key] += 1
    return fix_counts

def main(filepath: str):
    """
    Loads a trajectory JSON file, computes fix counts for all entries,
    and prints the results in a human-readable JSON format.

    Parameters:
    -----------
    filepath : str
        Path to the input JSON file containing trajectory data.
    """
    data = json.loads(Path(filepath).read_text())
    counts = compute_fix_counts(data)
    print(json.dumps(counts, indent=2))

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} PATH_TO_TRAJECTORIES_JSON")
        sys.exit(1)
    main(sys.argv[1])

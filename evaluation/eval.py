import pandas as pd
import numpy as np
import difflib
from difflib import SequenceMatcher
import re, ast
from collections import Counter, defaultdict
from typing import Tuple, List, Dict, Any
import json
from scipy.optimize import linear_sum_assignment


def normalize_string(input_string):
    """
    Recursively normalize strings within a nested data structure.

    This function processes the input which can be a string, list, tuple, or dictionary,
    and normalizes any string it finds by:
      - converting to lowercase
      - stripping leading and trailing whitespace
      - collapsing multiple spaces into a single space
    Additionally, it converts integers and floats to their string representation.

    Args:
        input_string (str, list, tuple, dict, int, float): The input to normalize.

    Returns:
        The normalized version of the input with the same structure,
        where all strings are lowercased, stripped, and cleaned, and
        numbers converted to strings.
    """
    #list: recursion
    if isinstance(input_string, list):
        return [normalize_string(item) for item in input_string]
    #tuple: recursion
    if isinstance(input_string, tuple):
         return tuple(normalize_string(item) for item in input_string)

    #dict: recursion
    if isinstance(input_string, dict):
        return { normalize_string(k): normalize_string(v) for k, v in input_string.items()}
        
    if isinstance(input_string, str):
        input_string = input_string.lower()
        input_string = input_string.strip()
        input_string = re.sub(r'\s+', ' ', input_string) #extra spaces

    # convert floats/int to strs
    if isinstance(input_string, (int, float)):
        input_string = str(input_string)
    
    return input_string

def ensure_traj_list(trajs):
    """
    Normalize trajectory input into a list of trajectory lists.

    This function ensures the input is formatted as a List[List[Dict]], where each
    inner list represents a trajectory composed of dictionaries.

    Parameters
    ----------
    trajs : dict, list, or any
        The raw trajectory input, which may be:
        - A single dictionary → treated as one step in one trajectory: [[dict]]
        - An empty list       → returned as-is: []
        - A list of lists     → assumed to be multiple trajectories: List[List[Dict]]
        - A list of dicts or a mixed list → treated as one trajectory: [List[Dict]]
        - Any other type      → raises ValueError

    Returns
    -------
    list of list of dict
        The normalized list of trajectories.

    """
    # 1) Single dict → one trajectory
    if isinstance(trajs, dict):
        return [[trajs]]

    # 2) Must be a list from here on
    if not isinstance(trajs, list):
        raise ValueError(f"Invalid trajectory format: {type(trajs)}")

    # 3) Empty list → no trajectories
    if not trajs:
        return []

    # 4) If every element is itself a list of dicts → assume already List[List[Dict]]
    if all(isinstance(sub, list) and sub and all(isinstance(step, dict) for step in sub)
           for sub in trajs):
        return trajs

    # 5) Otherwise treat this flat/mixed list as one trajectory
    return [trajs]

def is_step_list(x):
    """
    Check if the input is a valid list of steps or a nested list of steps.

    A step is defined as a dictionary. This function checks whether:
    - `x` is a list of dictionaries, or
    - `x` is a list of non-empty lists, where each inner list contains only dictionaries.

    Parameters
    ----------
    x : any
        The object to check.

    Returns
    -------
    bool
        True if `x` is:
        - A list of dictionaries (List[Dict]), or
        - A list of non-empty lists of dictionaries (List[List[Dict]]).
        Otherwise, returns False.
    """
    if not isinstance(x, list) or not x:
        return False
    # either a list of dicts …
    if all(isinstance(el, dict) for el in x):
        return True
    # … or a list of lists of dicts
    if all(isinstance(el, list) and el and all(isinstance(i, dict) for i in el) for el in x):
        return True
    return False
    
def flatten_steps(trajs):
    """
    Recursively flattens a nested list of trajectories into a flat list of tool names 
    and corresponding parameter tuples. Nested steps (i.e., lists of steps) are recursively unpacked.

    Parameters:
        trajs (list or dict): A single trajectory or a list of trajectories to process.

    Returns:
        tuple:
            - tools (list of str): List of tool names encountered in the flattened steps.
            - steps (list of tuples): Each tuple contains (tool_name, frozen_params), where 
              frozen_params is a tuple of (key, frozen_value) pairs. 
              If a step is malformed or invalid, "INVALID" is used as the tool name and an empty tuple is returned.
    """
    try:
        trajs = ensure_traj_list(trajs)
    except ValueError:
        return ['INVALID'], [('INVALID', ())]
    
    tools, steps = [], []

    for traj in trajs:
        for step in traj:

            #case 1: step is a list of substeps (nested)
            if is_step_list(step):
                sub_tools, sub_steps = flatten_steps(step)
                tools.extend(sub_tools)
                steps.extend(sub_steps)
                continue
        
            # case 2: step is a list but not of valid substeps (it is list of str or ints)
            if isinstance(step, list):
                tools.append("INVALID")
                steps.append(("INVALID", ()))
                continue

            # case 3: step isn't a dict at all
            if not isinstance(step, dict):
                tools.append("INVALID")
                steps.append(("INVALID", ()))
                continue

            # case 4: valid dict with tool name and tool input keys
            if 'tool_name' in step and 'tool_input' in step:
                tool = step['tool_name']
                tool_input = step['tool_input']
                if isinstance(tool_input, dict):
                    params = tuple(
                        (k, freeze_value(v))
                        for k, v in tool_input.items()
                    )
                else:
                    # if tool_input is None or not a dict
                    params = ()
            else:
                #case 5: dict doesn't have the expected keys
            
                if not step:  # empty dict {}
                    tools.append("INVALID")
                    steps.append(("INVALID", ()))
                    continue
                    
                # fallback freeze v if it's a dict
                # treat the first key as the tool name and the val as the tool input
                key = next(iter(step))
                tool = key
                val = step[key]
                if isinstance(val, dict):
                    params = tuple(
                        (k, freeze_value(subv)) for k, subv in val.items()
                    )
                else:
                    params = ()

            tools.append(tool)
            steps.append((tool, params))
    return tools, steps


def freeze_value(v):
    """
    Recursively converts a value into an immutable, hashable representation.

    This function transforms nested data structures such as dictionaries, lists, and sets 
    into tuples, which are immutable and hashable, making them suitable for use as keys in 
    dictionaries or elements in sets. The transformation preserves the structure and content 
    by recursively freezing all nested elements.

    Parameters:
        v: The input value to be frozen. It can be of any type, including dict, list, set, or others.

    Returns:
        An immutable version of the input:
          - dicts become tuples of (key, frozen_value) pairs,
          - lists become tuples of frozen elements,
          - sets become tuples of frozen elements,
          - other types are returned unchanged.
    """
    if isinstance(v, dict):
        #convert items into tuples of (key, frozen_value)
        return tuple((k, freeze_value(subv)) for k, subv in v.items())
        
    elif isinstance(v, list):
        #recursively convert each item in list into tuple
        return tuple(freeze_value(item) for item in v)
        
    elif isinstance(v, set):
        #recursively convert each item in set into tuple
        return tuple(freeze_value(item) for item in v)
        
    else:
        return v

def make_trajectory_set(trajs):
    """
    Converts one or more trajectories into a set of canonical, hashable representations.

    This function takes a trajectory or list of trajectories, normalizes them into a list if needed,
    then processes each trajectory by flattening nested steps and freezing parameter values. 
    Each trajectory is transformed into a canonical tuple representation that uniquely identifies 
    the sequence of tools and their parameters.

    Parameters:
        trajs (dict or list of dicts or list of lists of dicts): 
            A single trajectory (dict or flat list of dicts), 
            or a list of trajectories where each trajectory is a list of steps.

    Returns:
        set of tuples: 
            Each element in the set is a canonical tuple representing one trajectory.
            Each trajectory is a tuple of (tool_name, frozen_params) pairs, where frozen_params 
            is a tuple of (key, frozen_value) pairs with parameter values recursively frozen.
    """
    # 1) If it's a lone dict or flat list-of-dicts, wrap it to normalize str
    if isinstance(trajs, dict) or (
       isinstance(trajs, list) and all(isinstance(s, dict) for s in trajs)
    ):
        trajs = [trajs]

    seq_set = set() #to store the unique canonical trajs 
    
    for seq in trajs:
        _, steps = flatten_steps(seq)

        # freese param vals to make them hashable
        canonical = tuple(
            (
                tool,
                # params is originally a tuple of (k,v), re-freeze each v
                tuple((k, freeze_value(v)) for k, v in params)
            )
            for tool, params in steps
        )

        seq_set.add(canonical)

    return seq_set
    

def exact_match(gt_trajs, pred_trajs):
    """
    Check if the predicted trajectories exactly match the ground truth trajectories.

    This function converts both the ground truth trajectories and predicted trajectories
    into sets (using `make_trajectory_set`) and compares them for exact equality.
    The order of trajectories or steps within trajectories does not matter, as sets
    are unordered collections.

    Args:
        gt_trajs (list of list of dict): Ground truth trajectories, where each trajectory
            is a list of steps, and each step is a dictionary describing a tool invocation.
        pred_trajs (list of list of dict): Predicted trajectories with the same structure
            as `gt_trajs`.

    Returns:
        bool: True if the sets of ground truth and predicted trajectories are exactly equal,
            False otherwise.
    """
    return make_trajectory_set(gt_trajs) == make_trajectory_set(pred_trajs)


def count_elements(lst):
    """
    Count elements in a list, treating a list of lists differently from a single list.

    If the input is a list where every element is itself a list, 
    returns the number of those inner lists (i.e., the length of the outer list).

    Otherwise, treats the input as a single list of elements and returns 1.

    Args:
        lst (list): The list to count elements from.

    Returns:
        int: Number of elements counted based on the structure:
             - Number of inner lists if `lst` is a list of lists.
             - 1 if `lst` is a single list of elements. 0 if empty list
    """
    if not lst:
        return 0
    if all(isinstance(i, list) for i in lst):  # If the list is a list of lists
        return len(lst)
    else:
        return 1  # Otherwise, it's a single list with many elements

def trajectory_count_agreement(pred_traj, gt_traj):
    """
    Compare the counts of elements in two trajectory lists and calculate their agreement percentage.

    Uses the `count_elements` function to determine the number of elements in both the ground truth
    trajectory (`gt_traj`) and the predicted trajectory (`pred_traj`). Then computes the agreement
    percentage as (predicted count / ground truth count) * 100.
    
    The percentage indicates how the predicted count compares to the ground truth count:
    - A percentage of 100 means a perfect match between predicted and ground truth counts.
    - A percentage less than 100 means under-prediction (predicted count is less than ground truth).
    - A percentage greater than 100 means over-prediction (predicted count exceeds ground truth).
    
    Args:
        pred_traj (list): Predicted trajectory list, possibly a list of lists or single list.
        gt_traj (list): Ground truth trajectory list, similarly structured.

    Returns:
        tuple: A tuple of three values:
            - gt_count (int): Number of elements in the ground truth trajectory.
            - pred_count (int): Number of elements in the predicted trajectory.
            - percentage (float): Agreement percentage between predicted and ground truth counts.
    """
    gt_count = count_elements(gt_traj)
    pred_count = count_elements(pred_traj)
    
    if gt_count == 0:
        percentage = 0 if pred_count == 0 else 100  # Avoid division by zero
    else:
        percentage = (pred_count / gt_count) * 100
    
    return gt_count, pred_count, percentage

    
def compute_prf(tp: int, fp: int, fn: int) -> Tuple[float, float, float]:
    """
    Computes precision, recall, and F1 score from counts of true positives, false positives, and false negatives.

    Args:
        tp (int): Number of true positives — correctly predicted positive instances.
        fp (int): Number of false positives — incorrectly predicted positive instances.
        fn (int): Number of false negatives — missed positive instances (false negatives).

    Returns:
        Tuple[float, float, float]: A tuple containing:
            - precision (float): The fraction of predicted positives that are actually positive.
            - recall (float): The fraction of actual positives that are correctly predicted.
            - f1 (float): The harmonic mean of precision and recall, representing their balance.
    """
    #precision
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    #recall
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    #f1 score
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    
    return precision, recall, f1


def evaluate_tool_and_param_prf(pred_tools, pred_steps, gt_tools, gt_steps):
    """
    Computes precision, recall, and F1 scores for both tools and their parameters
    based on predicted and ground-truth lists.

    The evaluation is performed at two levels:
    1. Tool-level: treats each tool as an individual item and compares predicted
       tools to ground-truth tools using counts to compute true positives, false
       positives, and false negatives.
    2. Parameter-level: considers each (tool, parameter key, parameter value) triplet
       from the predicted and ground-truth steps and computes precision, recall,
       and F1 similarly.

    Args:
        pred_tools (List[str]): List of predicted tool names.
        pred_steps (List[Tuple[str, List[Tuple[str, str]]]]): List of predicted steps,
            where each step is a tuple of tool name and a list of (param_key, param_value) tuples.
        gt_tools (List[str]): List of ground-truth tool names.
        gt_steps (List[Tuple[str, List[Tuple[str, str]]]]): List of ground-truth steps,
            with the same structure as pred_steps.

    Returns:
        Dict[str, float]: Dictionary containing the precision, recall, and F1 scores for
            both tools and parameters with keys:
            - 'tool_precision'
            - 'tool_recall'
            - 'tool_f1'
            - 'param_precision'
            - 'param_recall'
            - 'param_f1'

    """
    # ---- TOOL-LEVEL PRF ----
    #count occurrences of each pred tool and gt tool
    pred_counter = Counter(pred_tools)
    gt_counter  = Counter(gt_tools)

    #all unique tools present in either gt or pred
    all_keys = set(pred_counter.keys()).union(gt_counter.keys())
    
    # True Positives: sum of minimum counts for each tool found in both pred and gt
    tp_tool = sum(min(pred_counter[k], gt_counter[k]) for k in all_keys)
    # False Positives: predicted counts exceeding ground truth counts
    fp_tool = sum(max(pred_counter[k] - gt_counter[k], 0) for k in all_keys)
    # False Negatives: ground truth counts exceeding predicted counts
    fn_tool = sum(max(gt_counter[k] - pred_counter[k], 0) for k in all_keys)

    tool_precision, tool_recall, tool_f1 = compute_prf(tp_tool, fp_tool, fn_tool)

    # ---- PARAM-LEVEL PRF ----
    gt_items = []
    #get (tool, param_key, param_value) triplets from gt
    for tool, params in gt_steps:
        for k, v in params:
            gt_items.append((tool, k, v))
    #get (tool, param_key, param_value) triplets from pred
    pred_items = []
    for tool, params in pred_steps:
        for k, v in params:
            pred_items.append((tool, k, v))
            
    #count occurrences of each pred and gt
    gt_item_counts   = Counter(gt_items)
    pred_item_counts = Counter(pred_items)

    # True positives = sum of minimum counts in intersection
    tp_param = sum(min(gt_item_counts[item], pred_item_counts[item])
                   for item in gt_item_counts)
    # Predicted extras beyond true positives
    fp_param = sum(pred_item_counts.values()) - tp_param
    # Ground-truth misses beyond true positives
    fn_param = sum(gt_item_counts.values()) - tp_param

    param_precision, param_recall, param_f1 = compute_prf(tp_param, fp_param, fn_param)


    return {
        'tool_precision': tool_precision,
        'tool_recall': tool_recall,
        'tool_f1': tool_f1,
        'param_precision': param_precision,
        'param_recall': param_recall,
        'param_f1': param_f1
    }

def contiguous_overlap_length(gt: List[Any], pred: List[Any]) -> int:
    """
    Computes the length of the longest contiguous subsequence (substring)
    that appears in both the ground truth and the predicted sequences.

    This is a variant of the Longest Common Substring problem (not LCS),
    where only *contiguous* matches are considered.

    Args:
        gt (List[Any]): The ground truth sequence.
        pred (List[Any]): The predicted sequence.

    Returns:
        int: Length of the longest contiguous match between gt and pred.
    """
    n, m = len(gt), len(pred)
    # dp[i][j] = length of longest suffix ending at a[i-1], b[j-1]
    dp = [[0]*(m+1) for _ in range(n+1)]
    max_len = 0

    for i in range(1, n+1):
        for j in range(1, m+1):
            #if curr elements match, extend previous substring
            if gt[i-1] == pred[j-1]:
                dp[i][j] = dp[i-1][j-1] + 1
                max_len = max(max_len, dp[i][j])
    return max_len

def contiguous_overlap_score(gt, pred):
    """
    Calculates the percentage of the ground truth sequence that is recovered
    as a single contiguous chunk in the predicted sequence.

    This is a recall-style metric measuring how much of the ground truth
    appears together, uninterrupted, in the prediction.

    Args:
        gt (List[Any]): The ground truth sequence.
        pred (List[Any]): The predicted sequence.

    Returns:
        float: Percentage of the ground truth captured in a single chunk, 
               rounded to two decimal places. Returns 0.0 if gt is empty.
    """
    length = contiguous_overlap_length(gt, pred)
    #how much of the gt did we get back in one chunk?
    return round((length / len(gt)) * 100, 2) if gt else 0.0
    
def aggregate_overlap_score(gt, pred):    
    """
    Computes the aggregate overlap score between two sequences as a percentage.

    This metric uses difflib's SequenceMatcher to find all matching contiguous
    blocks between the ground truth sequence (`gt`) and the predicted sequence (`pred`),
    sums their lengths, and calculates the percentage of the ground truth
    sequence covered by these matches.

    The score reflects how much of the ground truth sequence appears,
    possibly non-contiguously, within the predicted sequence, considering order
    within each matching block but allowing multiple separate matches.

    Args:
        gt (List[Any]): The ground truth sequence (list of elements).
        pred (List[Any]): The predicted sequence (list of elements).

    Returns:
        float: The percentage of the ground truth sequence covered by matching blocks
               in the prediction, rounded to two decimal places.
               Returns 0.0 if the ground truth sequence is empty.
    """
    matcher = difflib.SequenceMatcher(None, gt, pred)
    matching_blocks = matcher.get_matching_blocks()
    total_matches = sum(match.size for match in matching_blocks)
    return round((total_matches / len(gt)) * 100, 2) if gt else 0.0


def prefix_len(gt: List[str], pred: List[str]) -> int:
    """
    Computes the length of the longest contiguous prefix where 
    predicted and ground-truth sequences match exactly.

    This is useful for evaluating how many initial steps of a 
    predicted sequence are correct compared to the ground truth.

    Args:
        pred (List[str]): The predicted sequence.
        gt (List[str]): The ground-truth sequence.

    Returns:
        int: Number of matching steps from the start of the sequences.
    """
    cnt = 0
    for true_step, pred_step in zip(gt, pred):
        if true_step == pred_step:
            cnt += 1
        else:
            break
    return cnt

    
# 2) match & score helper bc the trajectories may not be in order inside the list for gt and pred
##we comapre each pred traj with gt to find the one with the highest match. this is the one we will compare
def match_and_avg(pred_seqs, gt_seqs, scorer, return_matches=False):
    """
    Matches each ground-truth sequence to the most similar predicted sequence 
    using the Hungarian algorithm (maximum bipartite matching), and averages 
    the resulting similarity scores.

    This is useful when ground truth and prediction each contain multiple 
    trajectories (i.e., lists of sequences) but may appear in different orders.

    Args:
        gt_seqs (List[List[Any]]): A list of ground-truth sequences.
        pred_seqs (List[List[Any]]): A list of predicted sequences.
        scorer (Callable[[List[Any], List[Any]], float]): A scoring function 
            that computes similarity between two sequences (e.g., LCS, prefix match).

    Returns:
        float: The average similarity score across best-matched pairs.
    """
    # build cost matrix of size len(gt) × len(pred)
    cost = np.zeros((len(gt_seqs), len(pred_seqs)))

    # cost[i,j] = –similarity(pred_j, gt_i)
    # neg because Hungarian algorithm finds minimum total cost,
    # but we want max total similarity.
    for i, gt in enumerate(gt_seqs):
        for j, pred in enumerate(pred_seqs): #get te LCS/F1 between two sequences
            cost[i, j] = -scorer(pred, gt)  # negative because Hungarian solves min‐cost
            
    #row ind is matchjed GT index; col_GT is corresponding Pred index 
    row_ind, col_ind = linear_sum_assignment(cost)

    #get similarity scores for the pairs we matched
    scores = [-cost[i, j] for i, j in zip(row_ind, col_ind)]
    
    if return_matches:
        return list(zip(col_ind, row_ind))
    else:
        return sum(scores) / len(scores) if scores else 0.0


def evaluate_overlap_tool_and_param(pred_tools, pred_steps, gt_tools, gt_steps):
    """
    Evaluates similarity between predicted and ground-truth tool/parameter trajectories 
    using several sequence-based metrics: contiguous LCS, aggregate overlap, and prefix match.

    This function converts tool+parameter steps into flat string sequences, aligns 
    predicted and ground-truth sequences using best-match pairing, and returns averaged scores.

    Metrics reported:
        - Contiguous LCS match (as %)
        - Aggregate overlap match (as %)
        - Prefix match (as %, normalized by ground-truth length)

    Args:
        pred_tools (List[str]): Sequence of predicted tools.
        pred_steps (List[Tuple[str, List[Tuple[str, str]]]]): Predicted (tool, param) steps.
        gt_tools (List[str]): Ground-truth tool sequence.
        gt_steps (List[Tuple[str, List[Tuple[str, str]]]]): Ground-truth (tool, param) steps.

    Returns:
        Dict[str, float]: Dictionary of evaluation scores, including:
            - 'lcs_percentage_tools'
            - 'lcs_percentage_params'
            - 'aggregate_percentage_tools'
            - 'aggregate_percentage_params'
            - 'prefix_percentage_tools'
            - 'prefix_percentage_params'
    """
    
     #build the “tool:param-string” lists for params‐LCS/prefix
    pred_param_seqs = [
        f"{tool}:{','.join(f'{k}={v}' for k, v in params)}"
        for tool, params in pred_steps
    ]
    gt_param_seqs = [
        f"{tool}:{','.join(f'{k}={v}' for k, v in params)}"
        for tool, params in gt_steps
    ]

    #wrap to lists so we can reuse match_and_avg
    tool_seqs_pred = [pred_tools]
    tool_seqs_gt = [gt_tools]
    param_seqs_pred = [pred_param_seqs]
    param_seqs_gt = [gt_param_seqs]


    # Calculate averages over sub-trajectories for contiguous_overlap_score
    avg_count_tools_pct = match_and_avg(tool_seqs_gt, tool_seqs_pred, contiguous_overlap_score)
    avg_count_params_pct = match_and_avg(param_seqs_gt, param_seqs_pred, contiguous_overlap_score)

    # Calculate averages for prefix length (normalized to percentage)
    avg_prefix_tools = match_and_avg(tool_seqs_gt, tool_seqs_pred, prefix_len)
    avg_prefix_params = match_and_avg(param_seqs_gt, param_seqs_pred, prefix_len)

    #noramlize by gt lengths
    gt_tool_len  = len(gt_tools) or 1
    gt_param_len = len(gt_param_seqs) or 1
    
    return {
        'lcs_percentage_tools': avg_count_tools_pct,
        'lcs_percentage_params': avg_count_params_pct,
        'prefix_percentage_tools': (avg_prefix_tools / gt_tool_len) * 100,
        'prefix_percentage_params': (avg_prefix_params / gt_param_len) * 100,
    }
    

def prepare_traj(raw_traj):
    """
    Process a raw trajectory string by normalizing and flattening it into tools and steps.

    This function performs the following:
    1. Normalizes the input raw trajectory string using `normalize_string`.
    2. Flattens the normalized trajectory into two lists: tools and steps, using `flatten_steps`.
    3. Returns the normalized string along with the extracted tools and steps.

    Args:
        raw_traj (str): The raw trajectory string to be processed.

    Returns:
        tuple:
            - norm (str): The normalized trajectory string.
            - tools (list): A list of tool names extracted from the normalized trajectory.
            - steps (list): A list of step details extracted from the normalized trajectory.
    """
    norm = normalize_string(raw_traj)
    tools, steps = flatten_steps(norm)
    return norm, tools, steps
    
def safe_evaluate(cell, ground_truth):
    """
    Safely evaluate a cell against the ground truth, handling exceptions.

    Attempts to evaluate the given `cell` using the `evaluate_cell` function with respect to
    the provided `ground_truth`. If `evaluate_cell` raises an exception during evaluation,
    the error is caught, an error message is printed, and a default pandas Series with 12 None
    values is returned to maintain consistent output format.

    Args:
        cell: The input cell or data to be evaluated.
        ground_truth: The reference or expected value against which the cell is evaluated.

    Returns:
        pd.Series: The result of `evaluate_cell(cell, ground_truth)` if successful;
                   otherwise, a pandas Series of length 12 filled with None.
    """
    try:
        return evaluate_cell(cell, ground_truth)
    except Exception as e:
        print(f"Error in evaluate_cell: {e}")
        return pd.Series([None] * 12)


def evaluate_single_trajectory(p_norm, g_norm,
                               p_tools, p_steps,
                               g_tools, g_steps):
    """
    Evaluates a single predicted trajectory against the ground truth trajectory,
    computing multiple metrics for both tools and their parameters.

    This function handles cases where the predicted output format is incorrect by returning zero scores
    for all metrics.

    Args:
        p_norm (str or list): Normalized predicted output or error indicator.
            If this contains or equals "incorrect_output_format_returned", evaluation
            will return zero scores.
        g_norm (any): Normalized ground truth output (not used directly in this function but
            included for API consistency).
        p_tools (List[str]): List of predicted tool names in the trajectory.
        p_steps (List[Tuple[str, List[Tuple[str, str]]]]): Predicted steps, where each step
            is a tuple containing the tool name and a list of (parameter_key, parameter_value) tuples.
        g_tools (List[str]): List of ground-truth tool names in the trajectory.
        g_steps (List[Tuple[str, List[Tuple[str, str]]]]): Ground-truth steps with the same structure as `p_steps`.

    Returns:
        Dict[str, float]: A dictionary containing the following evaluation metrics:
            - tool_precision: Precision of predicted tools.
            - tool_recall: Recall of predicted tools.
            - tool_f1: F1 score of predicted tools.
            - param_precision: Precision of predicted parameters.
            - param_recall: Recall of predicted parameters.
            - param_f1: F1 score of predicted parameters.
            - lcs_percentage_tools: longest contiguous subsequence (substring) for tools.
            - lcs_percentage_params: longest contiguous subsequence (substring) for parameters.
            - prefix_percentage_tools: Prefix match percentage for tools.
            - prefix_percentage_params: Prefix match percentage for parameters.
    """
    if isinstance(p_norm, str) and p_norm == "incorrect_output_format_returned" or \
   isinstance(p_norm, list) and "incorrect_output_format_returned" in p_norm:
        return {
            'tool_precision': 0.0,
            'tool_recall': 0.0,
            'tool_f1': 0.0,
            'param_precision': 0.0,
            'param_recall': 0.0,
            'param_f1': 0.0,
            'lcs_percentage_tools': 0.0,
            'lcs_percentage_params': 0.0,
            'prefix_percentage_tools': 0.0,
            'prefix_percentage_params': 0.0
        }

    #PRF (tools & params)
    prf_results = evaluate_tool_and_param_prf(p_tools, p_steps,
                                      g_tools, g_steps)
    #LCS + prefix (tools & params)
    lcs_results = evaluate_overlap_tool_and_param(p_tools, p_steps,
                                      g_tools, g_steps)

    # Combine all metrics into one dictionary
    results = {
        **prf_results,
        **lcs_results,
    }

    return results


        
def evaluate_cell(pred_cell, gt_cell):
    """
    Evaluate predicted cell output against ground truth cell output, handling multiple trajectories.

    This function compares predicted and ground truth outputs that may contain one or more sub-trajectories.
    It performs the following steps:

    1. Normalizes inputs into lists of sub-trajectories if necessary.
    2. Computes overall exact match and trajectory count agreement metrics.
    3. Prepares and cleans each sub-trajectory for evaluation.
    4. Extracts tool sequences from each trajectory for matching.
    5. Matches predicted trajectories to ground truth trajectories using
       the Hungarian algorithm.
    6. Evaluates each matched trajectory pair using `evaluate_single_trajectory`.
    7. Aggregates numeric metrics by averaging and boolean metrics by majority vote.
    8. Returns a dictionary of aggregated metrics, including global exact match
       and trajectory count agreement.

    Args:
        pred_cell (list or nested list): Predicted output cell, possibly containing multiple trajectories.
        gt_cell (list or nested list): Ground truth output cell, possibly containing multiple trajectories.

    Returns:
        dict: Aggregated evaluation metrics including:
            - exact_match (bool): Whether predicted and ground truth cells exactly match.
            - perc_count (float): Agreement on the number of trajectories.
            - Various precision, recall, F1, LCS, prefix, and aggregate metrics averaged over matched trajectories,
              as computed by `evaluate_single_trajectory`.
    """
    # split into sub‐trajectories
    def to_subs(x):
        if not isinstance(x, list):
            return [x]
        if x and isinstance(x[0], list):
            return x
        return [x]
        
    # overall metrics on the full set
    exact = exact_match(gt_cell, pred_cell)
    _, _, perc_count = trajectory_count_agreement(pred_cell, gt_cell)

    # get sub-trajectories
    pred_subs = to_subs(pred_cell)
    gt_subs   = to_subs(gt_cell)
    
    #prepare/clean all sub‐traj once
    P = [prepare_traj(s) for s in pred_subs]
    G = [prepare_traj(s) for s in gt_subs]

    ## getting just the tools for the traj matching
    pred_tools_seqs = [tools for _, tools, _ in P]
    gt_tools_seqs   = [tools for _, tools, _ in G]

    # Use Hungarian matching to pair corresponding trajectories
    matches = match_and_avg(
        pred_tools_seqs, gt_tools_seqs,
        scorer=lambda p, g: SequenceMatcher(None, p, g).ratio(),
        return_matches=True
    )

    # 5) evaluate each matched pair
    results = []
    for i, j in matches:
        p_norm, p_tools, p_steps = P[i]
        g_norm, g_tools, g_steps = G[j]
        results.append(evaluate_single_trajectory(p_norm, g_norm,
                               p_tools, p_steps,
                               g_tools, g_steps)
                                )
    # 6) average numeric metrics, majority‐vote exact_match
    agg = {}
    keys = list(results[0].keys())
    for k in keys:
        vals = [r[k] for r in results]
        if isinstance(vals[0], bool):
            agg[k] = sum(vals) / len(vals) >= 0.5
        else:
            agg[k] = sum(vals) / len(vals)
    # 7) reattach the global metrics
    agg['exact_match'] = exact
    agg['perc_count']   = perc_count
    return agg


def safe_literal_eval(x):
    """
    Safely evaluate a string to a Python object.

    If `x` is not a string, it is returned unchanged.
    If `x` is a string, the function first tries to parse it as JSON.
    If JSON parsing fails, it falls back to Python's `ast.literal_eval`.
    If both parsing attempts fail, the original string `x` is returned.

    Args:
        x (any): Input value to be evaluated.

    Returns:
        any: Parsed Python object if evaluation succeeds; otherwise, the original input.
    """
    if not isinstance(x, str):
        return x
    try:
        return json.loads(x)
    except json.JSONDecodeError:
        pass
        # then Python literal
    try:
        return ast.literal_eval(x)
    except (ValueError, SyntaxError):
        return x

def load_and_parse_df(path: str, traj_cols) -> pd.DataFrame:
    """
    Load a CSV file into a DataFrame and parse specified columns from string representations to Python objects.

    Reads the CSV file located at `path` into a pandas DataFrame. For each column name in `traj_cols`,
    applies `safe_literal_eval` to parse string representations of data structures (e.g., lists, dicts)
    into their corresponding Python objects.

    Args:
        path (str): File path to the CSV file.
        traj_cols (list of str): List of column names to parse in the DataFrame.

    Returns:
        pd.DataFrame: DataFrame with specified columns parsed from strings to Python objects.
    """
    
    df = pd.read_csv(path)
    
    for col in traj_cols:
        df[col] = df[col].apply(safe_literal_eval)
        
    return df


def compute_metrics(df, pred_columns):
    """
    Computes evaluation metrics for multiple prediction columns against ground truth trajectories in a DataFrame.

    For each specified prediction column in the DataFrame, this function applies the `safe_evaluate` function
    row-wise to compare the predicted trajectory with the ground truth trajectory. It collects the resulting
    metrics into separate DataFrames, prefixes the metric column names with the prediction column name, 
    and concatenates all these metrics back to the original DataFrame.

    Args:
        df (pandas.DataFrame): Input DataFrame containing prediction columns and a 'ground_truth_trajectory' column.
        pred_columns (list of str): List of column names in `df` that contain predicted trajectories to evaluate.

    Returns:
        pandas.DataFrame: A new DataFrame consisting of the original data along with appended evaluation metric columns 
        for each prediction column. Metric column names are prefixed with the corresponding prediction column name 
        for clarity.
    """
    all_metrics = []
    for col in pred_columns:
        metrics_df = df.apply(
            lambda row: pd.Series(safe_evaluate(row[col], row["ground_truth_trajectory"])),
            axis=1
        )
        # prefix new metric columns
        metrics_df = metrics_df.add_prefix(f"{col}_")
        all_metrics.append(metrics_df)
    
    return pd.concat([df] + all_metrics, axis=1)

def compute_grouped_metrics(df: pd.DataFrame, pred_cols: List[str], metrics: List[str]):
    """
    Compute aggregated statistics (mean and standard deviation) of specified metrics grouped by 'routine'.

    This function groups the DataFrame by the 'routine' column and calculates the mean and standard deviation
    for each metric in `metrics` for every prediction column in `pred_cols`. The resulting aggregated metrics
    are rounded to three decimal places. Multi-level column indexes from aggregation are flattened into
    single-level strings by joining the original names with an underscore.

    Args:
        df (pd.DataFrame): DataFrame containing metric columns and a 'routine' column for grouping.
        pred_cols (List[str]): List of prediction column prefixes to aggregate metrics for.
        metrics (List[str]): List of metric names (as suffixes to prediction columns) to aggregate.

    Returns:
        pd.DataFrame: A DataFrame grouped by 'routine' with aggregated metrics.
        Columns are named in the format "{prediction_column}_{metric}_{aggregation}", e.g., 
        "pred1_accuracy_mean", "pred1_accuracy_std".
    """
    #aggregation dict
    agg_dict = {
        f"{col}_{m}": ["mean", "std"]
        for col in pred_cols
        for m in metrics
    }
    

    grouped = (
        df
        .groupby("routine")
        .agg(agg_dict)
        .round(3)
        .reset_index()
    )
    
    #flatten multiindex cols into single strings
    new_cols = []
    for col in grouped.columns:
        if isinstance(col, tuple):
            # if second level is empty string, just keep first level
            if col[1] == '':
                new_cols.append(col[0])
            else:
                new_cols.append(f"{col[0]}_{col[1]}")
        else:
            new_cols.append(col)
    grouped.columns = new_cols
    return grouped

def create_summary_table(df: pd.DataFrame, pred_cols: List[str], mode: str):
    """
    Create a summary table of evaluation metrics grouped by routine and prediction model.

    For each combination of routine and prediction column, this function computes the
    mean and standard deviation of several performance metrics and formats them as 
    "mean ± std". 
    
    Parameters
    ----------
    df : pd.DataFrame
        The input DataFrame containing evaluation results. Each metric should be named
        in the format `{model_prefix}_{metric_name}` (e.g., 'py_model_exact_match').
    pred_cols : List[str]
        A list of column prefixes identifying prediction models (e.g., 'json_model', 'py_model').

    Returns
    -------
    pd.DataFrame
        A formatted summary table with one row per (routine, model) combination and columns for:
        - Routine
        - Model
        - Exact-Match (%)
        - Count (%)
        - Tool F1
        - Param F1
        - Contiguous Match Recall (CMR) % tools
        - Contiguous Match Recall (CMR) % params
        - Prefix % tools
        - Prefix % params
    """
    records = []
    #group data by routine col
    for routine_value, subdf in df.groupby("routine"):
        #loop thru each prediction model column
        for col in pred_cols:
            #get source type from prefix
            # src = "JSON" if col.startswith("json_") else "Python" if col.startswith("py_") else "Package"
            # model_name = f"{col.split('_',1)[1].title()} ({src})"
            model_name = f"{col.split('_',1)[1].title()} ({'JSON' if col.startswith('json_') else 'Python' if col.startswith('py_') else 'Package'})"
            prompt_type = None

            if mode == "extra_output":
                if col.startswith("package_trajectory"):
                    model_core = "package_trajectory"
                    model_name = "Package"
                    prompt_type = "Package"
                else:
                    parts = col.split("_")
                    prompt_type = parts[0]  # 'react' or 'vanilla'
                    routine_format = parts[1]
                    print('ROUTINE FORMAT', routine_format)
                    model_core = "_".join(parts[2:])  # e.g., 'json_llama4'
                    print('MODEL CORE', model_core)
                    src = "JSON" if "json" in routine_format else "Python" if "py" in routine_format else "Package"
                    model_name = f"{model_core.title()} ({src})"
  
            # helper to format mean±std (and scale exact_match by 100)

            def fmt(met, scale=1, digits=1):
                vals = subdf[f"{col}_{met}"].dropna()
                n   = vals.size
                mean = vals.mean() * scale
                sd   = vals.std(ddof=1) * scale
                se   = (sd / np.sqrt(n)) if n > 0 else np.nan
                return f"{mean:.{digits}f} ± {se:.{digits}f}"  # (n={n}) if you want to show n

    
            rec = {
                "Routine":          routine_value,
                "Model":            model_name,
                "Exact-Match (%)":  fmt("exact_match",    scale=100, digits=1),
                "Count (%)":        fmt("perc_count",     scale=1,   digits=1),
                "Tool F1":          fmt("tool_f1",        scale=1,   digits=3),
                "Param F1":         fmt("param_f1",       scale=1,   digits=3),
                "CMR % tools":      fmt("lcs_percentage_tools",  scale=1, digits=1),
                "CMR % params":     fmt("lcs_percentage_params", scale=1, digits=1),
                "Prefix % tools":   fmt("prefix_percentage_tools",  scale=1, digits=1),
                "Prefix % params":  fmt("prefix_percentage_params", scale=1, digits=1),
            }
            if mode == "extra_output":
                rec["Prompt Type"] = prompt_type

            records.append(rec)
            
    return pd.DataFrame.from_records(records)

def style_summary(summary_df: pd.DataFrame, metrics: List[str]):
    """
    Apply conditional formatting to summary metrics in a DataFrame for display.

    This function highlights metric values with colors based on their performance:
    - Green for perfect scores (1.0 or 100.0),
    - Yellow for high values (>= 0.75 or >= 75),
    - Light coral for low values (< 0.25 or < 25).

    The coloring is scale-aware, differentiating between 0–1 and 0–100 scales
    based on the numeric value of the mean before the "±" separator.

    Parameters
    ----------
    summary_df : pd.DataFrame
        A DataFrame containing summary statistics in the format "mean ± std".
    metrics : List[str]
        List of column names (metrics) to apply conditional formatting to.

    Returns
    -------
    pd.io.formats.style.Styler
        A Styler object with applied background color formatting for display in Jupyter notebooks or HTML rendering.
    """
    def color_means(cell_value):
        mean_str = cell_value.split(" ± ")[0]
        try:
            val = float(mean_str)
        except ValueError:
            return ""
        # perfect‐score green (1.0 for 0–1 metrics, 100.0 for 0–100 metrics)
        if val == 1.0 or val == 100.0:
            return "background-color: lightgreen"
        # check which scale we're on
        if val <= 1.0:
            # 0–1 scale
            if 0.75 <= val <= 1.00:
                return "background-color: yellow"
            if val < 0.25:
                return "background-color: lightcoral"
        else:
            # 0–100 scale
            if 75 <= val <= 100:
                return "background-color: yellow"
            if val < 25:
                return "background-color: lightcoral"
        return ""
    return summary_df.style.map(color_means, subset=metrics)
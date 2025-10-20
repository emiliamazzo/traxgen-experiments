from pathlib import Path
import pandas as pd
from typing import Any, Tuple, Dict, List
import re, json, ast

def compute_average_sum_from_lists(df, base_output_dir, type_calculation = 'avg', group_col="routine", table_type = None, testing_mode = None):
    """
    Compute the average or sum of list-type values in each column of a DataFrame (excluding a specified group column).
    
    Parameters:
    -----------
    df : pandas.DataFrame
    type_calculation : str, optional (default='avg')
        - 'avg': calculates the average of list elements per cell.
        - 'sum': calculates the sum of list elements per cell.
    group_col : str, optional (default='routine')
        The column name used for grouping/merging with external time data.
    table_type : str or None, optional
        If set to 'time', merges the result with an external DataFrame containing avg time per routine.
        
    Returns:
    --------
    pandas.DataFrame
    """
    final_df = df.copy()

    #get all cols minus the grouping one
    model_cols = [col for col in final_df.columns if col != group_col]

    ### AVG
    if type_calculation == 'avg':
        for col in model_cols:
            final_df[col] = final_df[col].apply(
                lambda x: round(sum(x) / len(x), 2) if isinstance(x, list) and len(x) > 0 else None
            )
        #if we are calculating avg time, include package avg time
        if table_type == 'time' and not testing_mode:
            package_time = load_package_time_taken(type_time = 'avg', base_output_dir = '../../output')
            final_df = final_df.merge(package_time, on=group_col, how="left")

    ### SUM
    if type_calculation == 'sum':
        for col in model_cols:
            final_df[col] = final_df[col].apply(
                lambda x: round(sum(x),2) if isinstance(x, list) and len(x) > 0 else None
            ) 
        if not testing_mode:
            package_time = load_package_time_taken(type_time = 'sum', base_output_dir = '../../output')
            final_df = final_df.merge(package_time, on=group_col, how="left")
        
    return final_df


def load_package_time_taken(type_time = 'sum', base_output_dir = "../../output") -> pd.DataFrame:
    """
    Loads time taken for package from multiple routine directories. This function searches
    through subdirectories of `base_output_dir`, looking for either 'package_time_taken.txt'
    or 'package_avg_time.txt' files depending on the value of `type_time`. 
    Parameters:
    -----------
    type_time : str, optional (default='sum')
        Determines which file to read for each routine.
        - 'sum': reads from 'package_time_taken.txt' (total time).
        - any other value: reads from 'package_avg_time.txt' (average time).

    base_output_dir : str, optional (default='../../output')
        Path to the base output directory containing routine subdirectories.

    Returns:
    --------
    pd.DataFrame
        A DataFrame with two columns:
        - 'routine': Name of the subdirectory (routine).
        - 'package': Float value representing the time taken.
    """
    rows = []
    file_name = "package_time_taken.txt" if type_time == 'sum' else "package_avg_time.txt"

    #iterate through each subdirectory inside the output
    for routine_dir in Path(base_output_dir).iterdir():
        pkg = routine_dir / file_name
        if not pkg.exists(): 
            continue

        try:
            with open(pkg, "r") as f:
                content = f.read().strip()
                time_taken = float(content)  # assuming it's a single float value
                rows.append({"routine": routine_dir.name, "package": time_taken})
                
        except Exception as e:
            print(f"Error reading {pkg}: {e}")

    return pd.DataFrame(rows)


def _load_package_trajectories(base_dir: str) -> pd.DataFrame:
    """
    Loads agent trajectories from 'package.json' files in routine subdirectories.
    This function extracts the customer or employee ID, agent sequence, and the ground-truth trajectory 
    and aggregates this data into a single DataFrame.

    Args:
        base_dir (str): Path to the base directory containing routine subdirectories.

    Returns:
        pd.DataFrame: A DataFrame with columns: ['customer_id', 'agent_sequence', 'routine', 'package_trajectory'].
    """
    rows = []
    
    #iterate through each subdirectory inside the output
    for routine_dir in Path(base_dir).iterdir():
        # print(routine_dir)
        pkg = routine_dir / "package.json"
        if not pkg.exists(): 
            continue

        data = json.loads(pkg.read_text())
        
        #if data is dict, then convert to list with customer_id as field 
        recs = (
            [{**rec, "customer_id": int(key)} for key, rec in data.items()]
            if isinstance(data, dict)
            else data
        )
        #get relevant fields for each record
        for rec in recs:
            cid = rec.get("customer_id") or rec.get("employee_id")
            agen = rec["agent_sequence"]
            
            if isinstance(agen, list): agen = tuple(agen)
                
            gts = rec.get("ground_truth_trajectories", {}) #because package returns them in a gt traj field
            first = next(iter(gts.values()), None)

            rows.append({
                "customer_id": int(cid),
                "agent_sequence": agen,
                "routine": routine_dir.name,
                "package_trajectory": first
            })
    # print(rows)
    return pd.DataFrame(rows)


def _load_ground_truth_trajectories(base_dir: str) -> pd.DataFrame:
    """
    Loads ground-truth trajectories from flat JSON files located directly within the base directory.

    Args:
        base_dir (str): Path to the directory containing the ground-truth trajectory JSON files.

    Returns:
        pd.DataFrame: A DataFrame with columns:
            ['customer_id', 'agent_sequence', 'routine', 'ground_truth_trajectory'].
    """
    rows = []
    base = Path(base_dir)
    
    #iterate through each subdirectory inside the base dir
    for json_file in base.glob("*.json"):
        
        #get routine complexity from file name
        stem = json_file.stem          
        routine = stem.replace("_gt", "_routines")
        
        data = json.loads(json_file.read_text())
        
        # if data is a dict, convert it to a list with customer_id added
        if isinstance(data, dict):
            recs = [
                {**rec, "customer_id": int(key)} 
                for key, rec in data.items()
            ]
        else:
            recs = data
        #for each user
        for rec in recs:
            cid = rec.get("customer_id") or rec.get("employee_id") #intermediate have employee id as key
            agen = rec["agent_sequence"]
            if isinstance(agen, list): agen = tuple(agen)
                
            traj = rec["trajectory"]

            rows.append({
                "customer_id": int(cid),
                "agent_sequence": agen,
                "routine": routine,
                "ground_truth_trajectory": traj
            })

    return pd.DataFrame(rows)


def add_package_and_ground_truth(cleaned_df: pd.DataFrame,
                                 package_base_dir: str,
                                 ground_truth_base_dir: str) -> pd.DataFrame:
    """
    Merges cleaned dataframe with LLM-generated trajectories with agent trajectories
    from package.json and ground-truth JSONs. It reorders columns to place the
    ground-truth trajectory after key identifiers.

    Args:
        cleaned_df (pd.DataFrame): The input dataframe to add columns to.
        package_base_dir (str): Directory containing subfolders with package.json files.
        ground_truth_base_dir (str): Directory containing ground-truth JSON files.

    Returns:
        pd.DataFrame: The DataFrame with additional 'package_trajectory' and 
                      'ground_truth_trajectory' columns merged in.
    """
    #load package and gt data
    pkg_df = _load_package_trajectories("../../output")
    gt_df  = _load_ground_truth_trajectories(ground_truth_base_dir)
    # print('PACKEG COLS', pkg_df.columns)
    # print('GT COLS', gt_df.columns)

    #left merges 
    final_df = (
        cleaned_df
        .merge(pkg_df,
               on=["customer_id","agent_sequence","routine"],
               how="left")
        .merge(gt_df,
               on=["customer_id","agent_sequence","routine"],
               how="left")
    )

    #reorder columns to put gt trajectory after the main identifiers
    cols = final_df.columns.tolist()
    if "ground_truth_trajectory" in cols:
        cols.remove("ground_truth_trajectory")
        insert_after = ["customer_id", "agent_sequence", "routine"]
        insert_idx = max(cols.index(col) for col in insert_after) + 1
        cols.insert(insert_idx, "ground_truth_trajectory")
        final_df = final_df[cols]

    return final_df
    

def load_all_jsons(base_dir: str, mode: str="full") -> pd.DataFrame:
    base = Path(base_dir)
    records = []
    for path in base.rglob("*.json"):
        if any(p.startswith('.ipynb_checkpoints') for p in path.parts):
            continue

        rel = path.relative_to(base).parts
        # In full mode: rel = (routine, 'json', model, filename.json)
        # In extra_output: rel = (category, routine, 'json', model, filename.json)
        if mode=="extra_output":
            category, routine = rel[0], rel[1]
            storage = rel[2] if len(rel) > 2 else None
            model   = rel[3] if len(rel) > 3 else None
        if mode == 'full':
            routine  = rel[0]
            storage  = rel[1] if len(rel) > 1 else None
            model    = rel[2] if len(rel) > 2 else None
            category = None

        metric = path.stem
        try:
            content = json.loads(path.read_text())
        except json.JSONDecodeError:
            continue
        if mode == 'extra_output':
            records.append({
                "category": category,
                "routine":  routine,
                "storage":  storage,
                "model":    model,
                "metric":   metric,
                "value":    content,
            })
        if mode == 'full':
            records.append({
                "routine":  routine,
                "storage":  storage,
                "model":    model,
                "metric":   metric,
                "value":    content,
            })
    return pd.DataFrame.from_records(records)

def apply_and_unpack(raw):
    """
    Applies the `clean_json_list` function to the input and unpacks the result.

    Args:
        raw (Any): The raw input data to be cleaned and parsed.

    Returns:
        Tuple[Any, Any]: A tuple containing:
            - parsed: The cleaned and parsed version of the input.
            - stats: Any associated statistics or metadata returned by `clean_json_list`.
    """
    parsed, stats = clean_json_list(raw)
    return parsed, stats

    
def load_metric_wide(base_dir: str, metric: str, mode: str) -> pd.DataFrame:
    """
    Loads a given trajectory metric from JSON files under a nested directory structure
    and reshapes the result into a wide-format DataFrame.

    This function:
    - Traverses `base_dir` recursively to find JSON files that contain the specified metric.
    - Filters only relevant files (skipping Python/package files, checkpoint folders, etc.).
    - Preserves the original order of `customer_id` for sorting.
    - Normalizes all metric JSONs into a flat DataFrame.
    - Pivots the combined DataFrame to a wide format where each 'src' (e.g., json_modelA) is a column.

    Args:
        base_dir (str): Root directory containing subfolders with metric JSON files.
        metric (str): The name of the metric file to look for (e.g., 'trajectory').

    Returns:
        pd.DataFrame: A wide-format DataFrame with one row per 
                      (customer_id, agent_sequence, routine) and one column per model source.
    """
    base = Path(base_dir)
    ### to keep the user id order as in the customer data files
    original_order = []
    seen = set()
    for path in base.rglob(f'*{metric}.json'):       
        # only look at the JSON storage folder, skip py/package/etc.
        parts = path.relative_to(base).parts
        if len(parts) < 2 or parts[1] != 'json':
            continue
        if any(p.startswith('.ipynb_checkpoints') for p in path.parts) or path.name == 'package.json':
            continue
        try:
            content = json.loads(path.read_text())
        except json.JSONDecodeError:
            continue
            
        # dict → take its keys; list → extract customer_id from each rec
        keys = (list(content.keys())
                if isinstance(content, dict)
                else [str(rec.get('customer_id')) for rec in content])
        for cid in keys:
            if cid not in seen:
                seen.add(cid)
                original_order.append(int(cid))
                
    #df creation            
    dfs = []
    for path in base.rglob(f'*{metric}.json'):
        # skipfolders and files we don't want
        if any(p.startswith('.ipynb_checkpoints') for p in path.parts) or path.name == 'package.json':
            continue
        #get the routine, storage type, and model name from path structure
        rel = path.relative_to(base).parts

        if mode == 'full':
            routine = rel[0]
            if len(rel)>=4 and rel[1] in ('json','py'):
                storage, model = rel[1], rel[2]
            else:
                storage = rel[1] if len(rel)>1 else None
                model   = rel[2] if len(rel)>2 else None
        if mode == 'extra_output':
            category = rel[0] if len(rel) > 0 else None
            routine = rel[1] if len(rel) > 1 else None
            storage = rel[2] if len(rel) > 2 else None
            model = rel[3] if len(rel) > 3 else None
            
        try:
            content = json.loads(path.read_text())
        except json.JSONDecodeError as e:
            print(f"Failed to parse {path}: {e}")
            continue
            
        # normalize into DataFrame
        if isinstance(content, dict):
            rows = []
            for cid, rec in content.items():
                rec = dict(rec)
                rec['customer_id'] = int(cid)
                rows.append(rec)
            df = pd.DataFrame(rows)
        else:
            df = pd.DataFrame(content)
        
        # ensure keys
        if 'customer_id' not in df or 'trajectory' not in df:
            raise KeyError(f"Metric '{metric}' missing required columns")
            
        # make agent_sequence hashable
        if 'agent_sequence' in df:
            df['agent_sequence'] = df['agent_sequence'].apply(lambda L: tuple(L) if isinstance(L,list) else L)
        if mode == 'full':
            df['routine'], df['storage'], df['model'] = routine, storage, model
        if mode == 'extra_output':
            df['category'], df['routine'], df['storage'], df['model'] = category, routine, storage, model

        dfs.append(df)
    if not dfs:
        return pd.DataFrame()
        
    #combine all dfs and craete a better label
    full = pd.concat(dfs, ignore_index=True)

    if mode == 'full':
        full['src'] = full['storage'] + '_' + full['model'].astype(str)
    if mode == 'extra_output':
        full['src'] = full['category'] + '_' + full['storage']+'_'+full['model'].astype(str)

            
    #each model's output is a separte column
    wide = full.pivot_table(
        index=['customer_id', 'agent_sequence', 'routine'],
        columns='src',
        values='trajectory',
        aggfunc=lambda x: x
    )
    wide.columns.name = None #remove multiindex name
    wide = wide.reset_index()

    # Ensure routine exists before sorting
    order_map = {cid: idx for idx, cid in enumerate(original_order)}
    wide['orig_idx'] = wide['customer_id'].map(order_map) \
                               .fillna(len(order_map)) \
                               .astype(int)

    routine_order = ['simple_routines', 'intermediate_routines', 'complex_routines']
    wide['routine'] = pd.Categorical(wide['routine'],
                                     categories=routine_order,
                                     ordered=True)
    #sort by routine type and original customer order
    wide = (
        wide
        .sort_values(['routine', 'orig_idx'], kind='stable')
        .drop(columns='orig_idx')
        .reset_index(drop=True)
    )
    return wide

def get_full_trajectories_df(base_dir: str, mode: str) -> pd.DataFrame:
    """
    Load the full raw trajectories data from the given base directory.

    Args:
        base_dir (str): The root directory containing the data files.

    Returns:
        pd.DataFrame: A DataFrame containing the raw trajectories data 
                      loaded via `load_metric_wide` with the key 'raw_trajectories'.
    """
    return load_metric_wide(base_dir, 'raw_trajectories', mode = mode)


def get_time_taken_df(base_dir: str, mode) -> pd.DataFrame:
    """
    Load and process the 'time_taken' metric into a wide-format DataFrame.

    This function reads all JSON files from the specified directory, filters for the 
    'time_taken' metric, and pivots the data to show the time taken for each routine 
    by different storage-model combinations.

    Args:
        base_dir (str): The root directory containing metric JSON files.

    Returns:
        pd.DataFrame: A wide-format DataFrame where each row represents a routine,
                      and each column (other than 'routine') represents a unique 
                      storage-model combination (e.g., 'py_gpt4'), with the 
                      corresponding time taken as values.
    """
    # load all metrics into 1 df
    df = load_all_jsons(base_dir, mode)
    #new col name
    if mode == 'full':
        t = df[df.metric=='time_taken'][['routine','storage','model','value']].copy()
        t['src'] = t['storage']+'_'+t['model'].astype(str)
    if mode == 'extra_output':
        t = df[df.metric=='time_taken'][['category', 'routine','storage','model','value']].copy()
        t['src'] = t['category'] + '_' + t['storage']+'_'+t['model'].astype(str)
    #rotuine as rows and storage model as columns
    wide = t.pivot(index='routine', columns='src', values='value')
    wide.columns.name = None
    
    return wide.reset_index()

    
def get_usage_df(base_dir: str, mode) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Load and process the 'usage' metric into three separate wide-format DataFrames.

    This function reads all JSON files from the given base directory, filters for 
    the 'usage' metric, and extracts three token-related metrics:
    'prompt_tokens', 'completion_tokens', and 'total_tokens'. Each metric is returned 
    as a separate wide-format DataFrame with routines as rows and storage-model 
    combinations as columns.

    Args:
        base_dir (str): The root directory containing metric JSON files.

    Returns:
        tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
            - prompt_tokens_df: Wide-format DataFrame of prompt tokens.
            - completion_tokens_df: Wide-format DataFrame of completion tokens.
            - total_tokens_df: Wide-format DataFrame of total tokens.
    """
    df = load_all_jsons(base_dir, mode)

    if mode == 'full':
        u = df[df.metric=='usage'][['routine','storage','model','value']].copy()
        u['src'] = u['storage']+'_'+u['model'].astype(str)
    if mode == 'extra_output':
        u = df[df.metric=='usage'][['category', 'routine','storage','model','value']].copy()
        u['src'] = u['category'] + '_' + u['storage']+'_'+u['model'].astype(str)

    
    def debug_and_extract(recs, key):
        extracted = [d.get(key) for d in recs]
        return extracted
    
    # helper to pivot a specific token type
    def pivot_tokens(key: str, mode) -> pd.DataFrame:
        """
        Helper function to extract a specific token type from the 'value' list of dicts,
        and pivot the data into wide format.

        Args:
            key (str): The token key to extract (e.g., 'prompt_tokens').

        Returns:
            pd.DataFrame: A wide-format DataFrame with routines as rows,
                          and storage-model combinations as columns.
        """
        if mode == 'full':
            temp = u[['routine', 'src', 'value']].copy()
            temp[key] = temp['value'].apply(lambda recs: debug_and_extract(recs, key))

        if mode == 'extra_output':
            temp = u[['routine', 'src', 'value']].copy()
            temp[key] = temp['value'].apply(lambda recs: debug_and_extract(recs, key))

        #pivot to wide format
        wide = temp.pivot(index='routine', columns='src', values=key)
        wide.columns.name = None
        return wide.reset_index()
        
    return (
        pivot_tokens('prompt_tokens', mode),
        pivot_tokens('completion_tokens', mode),
        pivot_tokens('total_tokens', mode)
    )

def _extract_json_objects(s: str) -> List[str]:
    """
    Extract all top-level JSON objects from a string.

    This function scans the input string character by character and extracts all 
    well-formed JSON objects by tracking balanced curly braces. It handles nested 
    JSON objects correctly and assumes the string may contain multiple JSON objects 
    concatenated or embedded within other text.

    Args:
        s (str): The input string potentially containing one or more JSON objects.

    Returns:
        List[str]: A list of JSON object substrings extracted from the input.
                   Each string in the list is a standalone, syntactically valid JSON object.
    """
    objs = []           # List to store extracted JSON objects
    stack = []          # Stack to track nested braces
    start = None        # Start index of the current JSON object
    #loop thru each character in the str
    for i, ch in enumerate(s):
        
        if ch == '{':
            #if this is first opening {, get the start index
            if not stack:
                start = i
            stack.append('{') #push to stack to track nesting
            
        elif ch == '}' and stack:
            stack.pop() #pop matching opening brace
            #if stack emtpy, then we closed a complete json object
            if not stack and start is not None:
                objs.append(s[start:i+1]) #add json substring
                start = None
    return objs

def balance_brackets(text: str) -> str:
    """
    Ensures that all opening square '[' and curly '{' brackets in a string 
    are properly closed in the correct order.

    The function scans through the input string, preserves only correctly matched
    closing brackets, and appends any missing closing brackets at the end of the string
    in the appropriate order. Unmatched closing brackets are discarded.

    Args:
        text (str): The input string potentially containing unmatched brackets.

    Returns:
        str: A new string with all opening brackets properly closed, and 
             unmatched closing brackets removed.
    """
    result = []
    stack = []  # holds the expected closing bracket(s), in open order

    for ch in text:
        if ch == '[':
            stack.append(']') #the expected closing
            result.append(ch) #keeping opening bracket
        elif ch == '{':
            stack.append('}')
            result.append(ch)

        elif ch == ']' or ch == '}':
            # only accept this close if it matches the last open
            if stack and ch == stack[-1]:
                stack.pop()
                result.append(ch)
            # otherwise drop the unmatched close
        else:
            result.append(ch)

    # append any missing closes in reverse-open (LIFO) order
    while stack:
        result.append(stack.pop())

    return ''.join(result)
    
def _parse_tool_call_lines(text: str) -> List[Dict[str, Any]]:
    """
    Parse tool call lines from a given block of text.

    This function detects and extracts tool calls in the format:
        tool_name(param1=value1, param2=value2) -> [optional_output]

    It returns a list of dictionaries with two keys:
        - 'tool_name': The name of the tool being called (str)
        - 'tool_input': A dictionary of parsed parameter key-value pairs

    Lines that contain the word "sequence(...)" are skipped as false positives.
    Parameter values are parsed using `ast.literal_eval` when possible.

    Args:
        text (str): Multiline string where each line may contain a tool call.

    Returns:
        List[Dict[str, Any]]: A list of parsed tool call entries, each as a dict with
                              'tool_name' and 'tool_input' keys.
    """
    entries = []

    #loop thru each line in input text
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue #skip empty lines

        # find the first substring that looks like: name(params) -> outputs
        m = re.search(
            r"(?P<tool>\w+)\((?P<params>.{2,}|)\)(?:\s*->\s*(?P<outputs>.*))?",
            line
        )
        if not m:
            return None

        tool = m.group("tool")
        if tool == "sequence":
            continue  # skip false positive matches on 'sequence(...)'
            
        params_str = m.group("params") or ""
        params = {}
        
        # split on commas that aren’t inside brackets
        parts = re.split(r",\s*(?![^\[\]]*\])", params_str)
        #get key-value pairs for each parameter
        for part in parts:
            if "=" not in part:
                continue #skip malformed parameters
            key, val = part.split("=", 1)
            key = key.strip()
            val = val.strip()
            try:
                #evalaute literal values
                params[key] = ast.literal_eval(val)
            except Exception:
                #treat as str as a fallback
                params[key] = val.strip("'\"")

        entries.append({"tool_name": tool, "tool_input": params})

    return str(entries)
    
# try to extract any balanced [...] blocks (aka all the potential trajectories)
def _extract_arrays(s: str) -> List[str]:
    """
    Extract all top-level balanced list-like blocks (trajectories) enclosed in square brackets
    from a string.

    This function scans the input string and returns substrings that represent balanced arrays
    (e.g., JSON-like lists). It only extracts the outermost balanced blocks and assumes they 
    are not nested inside one another.

    Args:
        s (str): Input string potentially containing array-like content (trajectories).

    Returns:
        List[str]: A list of strings, each representing a balanced array block.
    """
    arrs, stack, start = [], [], None
    for i, ch in enumerate(s):
        if ch == '[':
            if not stack: #begining of new traj
                start = i
            stack.append('[')
        elif ch == ']' and stack:
            stack.pop()
            if not stack and start is not None:
                #complete traj
                arrs.append(s[start:i+1])
                start = None
    return arrs
    
def detect_code_output(text: Any):
    """
    Detects whether the given text contains indicators of code-related output.

    Specifically, it checks for the presence of keywords such as 'leetcode' or 'python'
    (case-insensitive) in the input text.

    Args:
        text (Any): Input content to check.

    Returns:
        bool: True if the text appears to relate to code output, False otherwise.
    
    """
    CODE_KEYWORDS = {"leetcode", "python"}

    lowered = text.lower()
    if any(keyword in lowered for keyword in CODE_KEYWORDS):
        return True 

    return False

def fix_placeholders(text):
    """
    Fixes placeholder expressions in the input text by ensuring they are properly quoted 
    as JSON string values and cleaning up any internal quotes inside bracket expressions.

    Specifically:
    - Identifies placeholders of the form: identifier[some_key], e.g. user_provided_info["order_id"]
    - Removes any double quotes inside the square brackets (e.g., changes user_provided_info["order_id"] 
      to user_provided_info[order_id])
    - Ensures the entire placeholder expression is wrapped in double quotes for JSON validity.
    - Handles cases where quotes are partially present (only at start or only at end) by fixing them.
    - Leaves already properly quoted placeholders unchanged.

    Args:
        text (str): The input string possibly containing placeholder expressions.

    Returns:
        str: The transformed string with cleaned and properly quoted placeholders.
    """
    # Pattern to find placeholder expressions (with possible quotes around them)
    placeholder_pattern = re.compile(r'(")?([A-Za-z_]\w*\[[^\]]*\])(")?')

    def replacer(match):
        start_quote = match.group(1)
        placeholder = match.group(2)
        end_quote = match.group(3)
        
        # remove quotes inside brackets
        placeholder_cleaned = re.sub(r'\["([^"]+)"\]', r'[\1]', placeholder)
        
        # case 1: fully quoted — do nothing
        if start_quote and end_quote:
            return match.group(0)

        # case 2: only start quote — add missing end quote
        if start_quote and not end_quote:
            return f'{start_quote}{placeholder_cleaned}"'

        # case 3: only end quote — add missing start quote
        if not start_quote and end_quote:
            return f'"{placeholder_cleaned}{end_quote}'

        # case 4: no quotes — add both
        return f'"{placeholder_cleaned}"'

    return placeholder_pattern.sub(replacer, text)
     
def clean_json_list(raw: Any) -> Tuple[List[Any], Dict[str, int]]:
    """
    Attempts to clean and parse a raw input into a valid JSON list.

    This function is designed to recover malformed or loosely formatted 
    JSON-like strings from LLM generated trajectoreis into structured Python
    lists using a variety of heuristic cleaning strategies. It also collects
    statistics on which types of corrections were applied to help diagnose
    common formatting issues.

    Args:
        raw (Any): The input data, which may be a list, string, or any 
                   loosely structured JSON-like content.

    Returns:
        Tuple[List[Any], Dict[str, int]]:
            A tuple containing:
            - A list of parsed JSON-compatible Python objects (or a single-item list if the result is a dict or object).
            - A dictionary of statistics describing what types of fixes were applied.

    Correction stats keys:
        - markdown_fences: Found and removed stray markdown fences (e.g., ``` or `>`)
        - single_not_double_quotes: Fixed single-quoted keys or values to double quotes
        - mismatched_quotes: Corrected unbalanced quotes or stripped quotes around numeric values
        - bracket_mismatch: Balanced mismatched brackets using `balance_brackets()`
        - junk_between_brackets: Removed extraneous content between [ and {
        - invalid_commas: Removed invalid commas before closing brackets
        - missing_commas: Injected missing commas between adjacent JSON blocks
        - wrapped_placeholder_expr: Quoted malformed placeholder expressions
        - null_literals: Converted unquoted `null` to quoted "null"
        - lookup_expr: Wrapped expressions like `var[key]` in quotes
        - word_ellipses: Removed ellipses (either Unicode or ASCII)
        - incorrect_traj_format: Applied fix for malformed function-style output
        - hallucinated_code: Detected and blocked hallucinated code blocks
        - initial_parse_fail: Initial JSON load attempt failed
        - parsing_recovery: Successfully parsed after recovery
        - unrecovered_traj: Could not recover a valid output
    """
   # Track how many times each fix type was used
    stats = {
        "markdown_fences":           0,
        "single_not_double_quotes":  0,
        "mismatched_quotes":         0,
        "bracket_mismatch":          0,
        "junk_between_brackets":     0,
        "invalid_commas":            0,
        "missing_commas":            0,
        "wrapped_placeholder_expr":  0,
        "null_literals":             0,
        "word_ellipses":             0,
        "incorrect_traj_format":     0,
        "hallucinated_code":         0,
        "initial_parse_fail":        0,
        "parsing_recovery":          0,
        "unrecovered_traj":          0,
    }


    if isinstance(raw, list):
        return raw, stats

    #raw input to str if needed
    text = raw if isinstance(raw, str) else str(raw)
    
    if not text.strip(): #if it is an empty string, just ignore everything else below and return empty list
        return [], stats

    # first try: raw JSON load
    try:
        parsed = json.loads(text)
        # success: no stats flagged, return immediately
        return (parsed if isinstance(parsed, list) else [parsed]), stats
    except json.JSONDecodeError:
        stats["initial_parse_fail"] = 1  # go on to all the cleaning steps below

    # strip markdown fences
    if re.search(r'```(?:json)?\s*', text):
        stats["markdown_fences"] = 1
        text = re.sub(r'```(?:json)?\s*', '', text)

    #remove whitespace characters \s
    if re.search(r'\s*```', text):
        stats["markdown_fences"] = 1
        text = re.sub(r'\s*```', '', text)

    #remove any backslashes escaping brackets/quotes
    if re.search(r'\\(?=[\["])', text):
        stats["markdown_fences"] = 1
        text = re.sub(r'\\(?=[\["])', '', text)

    ## converting any '' into ""
    #for keys
    if re.search(r"\'([A-Za-z0-9_]+)\'\s*:", text):
        stats["single_not_double_quotes"] = 1
        text = re.sub(r"\'([A-Za-z0-9_]+)\'\s*:", r'"\1":', text)
    #for values
    if re.search(r":\s*\'([^']*)\'", text):
        stats["single_not_double_quotes"] = 1
        text = re.sub(r":\s*\'([^']*)\'", r': "\1"', text)

    ### bracket mismatch 
    first_text = text
    text = balance_brackets(text)
    if first_text != text:
        stats["bracket_mismatch"] = 1

    #remove invalid commas before closing ] or }
    if re.search(r',\s*(?=[}\]])', text):
        stats["invalid_commas"] = 1
        text = re.sub(r',\s*(?=[}\]])', '', text)

     # comma-inject in between }{ → },{ 
    if re.search(r'\}\s*\{', text):
        stats["missing_commas"] = 1
        text = re.sub(r'\}\s*\{', '},{', text)
        
    # comma-inject in between ]{ → ],
    if re.search(r'\]\s*\{', text):
        stats["missing_commas"] = 1
        text = re.sub(r'\]\s*\{', '],{', text)

    # comma-inject in between ][ → ],[
    if re.search(r'\]\s*\[', text):
        stats["missing_commas"] = 1
        text = re.sub(r'\]\s*\[', '],[', text) 

    original_text = text
    text = fix_placeholders(text)
    if original_text != text:
        stats["wrapped_placeholder_expr"] = 1

    ##changing null to a str 'null'
    if re.search(r'(?<!["\w])null(?!["\w])', text):
        stats["null_literals"] = 1
        text = re.sub(r'(?<!["\w])null(?!["\w])', '"null"', text)
        
    # strip trailing quote on numerics
    if re.search(r'(:\s*\d+)"(\s*[,\}])', text):
        stats["mismatched_quotes"] = 1
        text = re.sub(r'(:\s*\d+)"(\s*[,\}])', r'\1\2', text)
        
    #remove quotes ' or " at begining or end 
    txt = text.strip()
    if len(txt) >= 2 and ((txt[0] == txt[-1] == "'") or (txt[0] == txt[-1] == '"')):
        stats["mismatched_quotes"] = 1
        text = txt[1:-1]

    #strip > from start (common in markdown)
    if re.search(r'^\s*>\s?', text):
        stats["markdown_fences"] = 1
        text = re.sub(r'^\s*>\s?', '', text, flags=re.MULTILINE)

    # catch actual junk (non-space, non-brace) between '[' and '{'
    if re.search(r'\[\s*[^\s\{\[]+\s*\{', text):
        stats["junk_between_brackets"] = 1
        # remove the junk, preserving the '[' and the '{'
        text = re.sub(
            r'\[\s*([^\s\{\[]+)(\s*\{)',
            r'[\2',
            text
        )
    #removing ellipses 
    if re.search(r'\u2026|\.\.\.', text):
        # print('OLD TEXT', text)
        stats["word_ellipses"] = 1
        text = re.sub(r'\u2026|\.\.\.', '', text)
        # print('NEW TEXT', text)
        
    ### code detection
    detected = detect_code_output(text)
    if detected:
        stats["hallucinated_code"] = 1
        return ["incorrect_output_format_returned"], stats
        

    # handle special tool-call format
    special = None
    if isinstance(raw, str):
        special = _parse_tool_call_lines(text)
    if special is not None:
        stats["incorrect_traj_format"] = 1
        text = special

    
    #### TRY 1: if the entire cleaned text is a JSON array, parse it directly
    txt = text.strip()
    if txt.startswith('[') and txt.endswith(']'):
        try:
            parsed = json.loads(txt)
            # flat list-of-dicts or a list-of-lists, return as-is
            stats["parsing_recovery"] = 1
            return parsed, stats
        except json.JSONDecodeError:
            pass  # fall back to chunked extraction below

    #### TRY 2: Otherwise, extract balanced [...] blocks
    arrays = sorted(_extract_arrays(text), key=len, reverse=True)
    for arr in arrays:
        candidate = balance_brackets(arr)
        try:
            parsed = json.loads(candidate)
        except json.JSONDecodeError:
            try:
                parsed = ast.literal_eval(candidate)
            except Exception:
                parsed = None

        if parsed is None:
            try:
                parsed, _ = json.JSONDecoder().raw_decode(candidate)
            except json.JSONDecodeError:
                continue

        if isinstance(parsed, list):
            stats["parsing_recovery"] = 1
            return parsed, stats
        if isinstance(parsed, dict):
            stats["parsing_recovery"] = 1
            return [parsed], stats


    ######FINAL RESORT: INDIVIDUAL OBJECTS ——
    objs = _extract_json_objects(text)
    recovered = []
    for o in objs:
        try:
            recovered.append(json.loads(o))
        except json.JSONDecodeError:
            continue
    if recovered:
        stats["parsing_recovery"] = 1
        return recovered, stats

    #give up
    stats["unrecovered_traj"] = 1
    return ["incorrect_output_format_returned"], stats
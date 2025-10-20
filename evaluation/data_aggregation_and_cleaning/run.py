import argparse
import os
from pathlib import Path
import pandas as pd

from utils import (
    get_full_trajectories_df,
    get_time_taken_df,
    get_usage_df,
    apply_and_unpack,
    compute_average_sum_from_lists,
    add_package_and_ground_truth
)

def main(output_dir: str, base_output_dir: str, gt_dir: str, mode:str = 'full'):

    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    # Raw trajectories
    raw_df = get_full_trajectories_df(base_output_dir, mode = mode)

    raw_df_augmented = add_package_and_ground_truth(
    raw_df,
    package_base_dir="../../output",
    ground_truth_base_dir="../ground_truth_trajectories"
)
    raw_df_augmented.to_csv(out_path / 'raw_df.csv', index=False)

    # Clean and stats
    if mode == 'full':
        raw_cols = [
            "json_deepseek", "json_gemini", "json_gpt4.1",
            "json_llama4",  "json_mistral", "json_sonnet",
            "py_deepseek",   "py_gemini",   "py_gpt4.1",
            "py_llama4",    "py_mistral",  "py_sonnet"
        ]
    if mode == 'extra_output':
        raw_cols = [
            "fewshot_json_llama4", "fewshot_json_sonnet",
            "fewshot_py_llama4", "fewshot_py_sonnet",
            "vanilla_json_llama4", "vanilla_json_sonnet",
            "vanilla_py_llama4", "vanilla_py_sonnet"
        ]
    if mode == 'tree':
        raw_cols = [
            "py_llama4", "py_sonnet", "py_gpt4.1"
        ]
        
    cleaned_df = raw_df.copy()
    stats_dicts = {}
    for col in raw_cols:
        parsed_and_stats = raw_df[col].apply(apply_and_unpack)
        cleaned_df[col] = parsed_and_stats.apply(lambda tup: tup[0])
        stats_dicts[col] = parsed_and_stats.apply(lambda tup: tup[1])

    stats_expanded = pd.DataFrame()
    for col, stats in stats_dicts.items():
        df_stats = pd.json_normalize(stats)
        df_stats.columns = [f"{col}__{c}" for c in df_stats.columns]
        stats_expanded = pd.concat([stats_expanded, df_stats], axis=1)
    stats_expanded["routine"] = raw_df["routine"]

    long = stats_expanded.reset_index(drop=True).melt(
        id_vars=["routine"],
        var_name="model__metric",
        value_name="flag"
    )
    long[["model", "metric"]] = long["model__metric"].str.split("__", expand=True)
    metric_output = (
        long.groupby(["routine", "model", "metric"], observed=True)["flag"]
            .sum()
            .unstack(fill_value=0)
    )
    priority_cols = ['initial_parse_fail', 'parsing_recovery', 'unrecovered_traj']
    metric_output = metric_output[
        priority_cols + [c for c in metric_output.columns if c not in priority_cols]
    ]
    metric_output.to_csv(out_path / 'metric_output.csv')
    # Add trajectories
    final_cleaned_df = add_package_and_ground_truth(
        cleaned_df,
        package_base_dir=base_output_dir,
        ground_truth_base_dir=gt_dir
    )
    final_cleaned_df.to_csv(out_path / 'final_cleaned_df.csv', index=False)

    # Time and usage stats
    time_df = get_time_taken_df(base_output_dir, mode = mode)
    average_time = compute_average_sum_from_lists(time_df, base_output_dir, table_type = 'time')
    average_time.to_csv(out_path / 'average_time.csv', index=False)

    sum_time = compute_average_sum_from_lists(time_df,base_output_dir, 'sum')
    sum_time.to_csv(out_path / 'sum_time.csv', index=False)


    prompt_tok, complet_tok, tot_tok = get_usage_df(base_output_dir, mode)
    average_prompt_tok = compute_average_sum_from_lists(prompt_tok,base_output_dir)
    average_prompt_tok.to_csv(out_path / 'average_prompt_tok.csv', index=False)
    average_complet_tok = compute_average_sum_from_lists(complet_tok, base_output_dir)
    average_complet_tok.to_csv(out_path / 'average_complet_tok.csv', index=False)
    average_tot_tok = compute_average_sum_from_lists(tot_tok, base_output_dir)
    average_tot_tok.to_csv(out_path / 'average_tot_tok.csv', index=False)

    print(f"All evaluation DataFrames saved to {out_path.resolve()}")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Generate evaluation DataFrames and save CSVs.'
    )
    parser.add_argument(
        '--output-dir', '-o',
        default='evaluation_dfs',
        help='Directory to save output CSVs.'
    )
    parser.add_argument(
        '--base-dir', '-b',
        default='../../output',
        help='Base directory of raw JSON outputs.'
    )
    parser.add_argument(
        '--gt-dir', '-g',
        default='ground_truth_trajectories',
        help='Ground truth trajectories directory.'
    )
    parser.add_argument('--mode', '-m', default='full', choices=['full', 'extra_output', 'tree'],
                        help='Which model columns to process')
    args = parser.parse_args()
    main(args.output_dir, args.base_dir, args.gt_dir, args.mode)
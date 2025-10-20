from eval import *
import argparse
import os

def main(mode):
    if mode == 'full':
        traj_cols = [
            "ground_truth_trajectory",
            "json_deepseek","json_gemini","json_gpt4.1","json_llama4","json_mistral","json_sonnet",
            "py_deepseek","py_gemini","py_gpt4.1","py_llama4","py_mistral","py_sonnet",
            "package_trajectory"
        ]
        df = load_and_parse_df("evaluation_dfs/final_cleaned_df.csv", traj_cols)

        store_path = 'output'
        
    if mode == 'extra_output':
        traj_cols = [
            "ground_truth_trajectory",
            "fewshot_json_llama4", "fewshot_json_sonnet",
            "fewshot_py_llama4", "fewshot_py_sonnet",
            "vanilla_json_llama4", "vanilla_json_sonnet",
            "vanilla_py_llama4", "vanilla_py_sonnet",
            "package_trajectory"]

        df = load_and_parse_df("extra_output/evaluation_dfs/final_cleaned_df.csv", traj_cols)

        store_path = 'extra_output'

    if mode == 'tree':
        traj_cols = [
            "ground_truth_trajectory",
            "py_sonnet",	
            "py_llama",
            "py_gpt4.1"
        ]
        df = load_and_parse_df("tree_output/final_tree_output.csv", traj_cols)

        store_path = 'tree_output'

    pred_cols = traj_cols[1:]  # everything except ground_truth_trajectory

    df = compute_metrics(df, pred_cols)
    full_path = os.path.join(store_path, 'final_cleaned_df.csv')
    df.to_csv(full_path, index = False)
    
    metrics = [
        "exact_match",
        "perc_count",
        "tool_f1",
        "param_f1",
        "lcs_percentage_tools",
        "lcs_percentage_params",
        "prefix_percentage_tools",
        "prefix_percentage_params",
    ]
    grouped = compute_grouped_metrics(df, pred_cols, metrics)

    summary_df = create_summary_table(df, pred_cols, mode)
    
    sum_path = os.path.join(store_path, "outine_model_summary.csv")

    summary_df.to_csv(sum_path, index=False)
    
    print(f"Wrote summary file to {sum_path}")

    metrics = ["Exact-Match (%)", "Count (%)",
               "Tool F1", "Param F1",
               "CMR % tools", "CMR % params",
               "Prefix % tools", "Prefix % params"]
    
    styled = style_summary(summary_df, metrics)
    styled_html = os.path.join(store_path, "routine_model_summary.html")
    styled_excel = os.path.join(store_path, "routine_model_summary.xlsx")
    styled.to_html(styled_html)
    styled.to_excel(styled_excel, engine="openpyxl", index=False)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', required=True, choices=['full', 'extra_output', 'tree'], help="Which mode to run: 'full' or 'extra_output'")
    args = parser.parse_args()
    main(args.mode)
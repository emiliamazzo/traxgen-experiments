# Traxgen: Ground-Truth Trajectory Generation for AI Agent Evaluation

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)
[![NeurIPS 2025 Workshop](https://img.shields.io/badge/NeurIPS%202025%20Workshop-blueviolet.svg)](https://neurips.cc/Conferences/2025)

Trajectories are the ordered sequence of tool calls or decisions an AI agent makes to complete a task.

This repository accompanies our NeurIPS 2025 Workshop paper introducing **Traxgen**, a Python toolkit that generates deterministic, gold-standard trajectories for AI Agent evaluation from structured workflows, running 17,000× faster than LLMs.

We provide tools for generating, evaluating, and benchmarking trajectories using different LLMs and **Traxgen**. It supports both natural language (NL) and JSON-based approaches to trajectory generation.

## Experimentation Setup

Experiments vary by:

- **Prompting strategy:** Vanilla, ReAct, and ReAct few-shot.
- **Input format:** Natural language vs. JSON.
- **Workflow complexity:** Simple, intermediate, and complex.

We evaluate both **Traxgen** and **six LLM baselines**, chosen because LLMs represent the predominant approach to trajectory synthesis in recent literature.

Outputs are compared to human-validated reference trajectories for all conditions.

## Project Structure

```
.
├── experimentation/                # Scripted experiments and model runs
│   ├── run.py                      # Entry point for running all LLM experiments
│   ├── llm_utils.py                # LLM helper functions
│   ├── prompts.py                  # Prompt templates for each routine
│   └── utils.py                    # Shared helper functions
│
├── package_experiment              # Generating trajectories via traxgen
│   ├── complex_routine_data.py
│   ├── intermediate_routine_data.py
│   ├── simple_routine_data.py
│   └── experimenter.py             # Entrypoint
│
├── output/                         # Main model outputs (trajectories and stats)
│   ├── {workflow_complexity}/{prompt_format}/{model}/
│   │   ├── raw_trajectories.json   # Model-generated steps
│   │   ├── cleaned_trajectories.json
│   │   ├── fix_counts.json
│   │   ├── time_taken.json
│   │   └── usage.json              # Token usage statistics
│
├── extra_output/                   # Few-shot and vanilla baseline results
│   └── {fewshot, vanilla}/
│
├── evaluation/                     # Data cleaning, aggregation, and metrics
│   ├── run.py                      # Aggregates all outputs and computes metrics
│   ├── eval.py                     # Core evaluation logic
│   ├── data_aggregation_and_cleaning/
│   │   ├── utils.py
│   │   └── run.py
│   ├── ground_truth_trajectories/  # Human-verified gold trajectories
│   │   ├── simple_gt.json
│   │   ├── intermediate_gt.json
│   │   └── complex_gt.json
│   └── evaluation_dfs/             # CSV summaries of evaluation results
│
├── evaluation_tree/                # DFSDT
│   ├── calculate_avg_time.py
│   ├── convert_json_to_csv.py
│   ├── ground_truth_trajectory_tree/
│   └── intent/                     # Each intent folder holds inputs, outputs, and timing per model
│
├── test_data
│   ├── customer_data/              # User data
│   ├── data_creation/              # User data creation
│   └── workflows/                  # Each workflow (JSON & NL) organized by complexity
│
├── tree_algo                       # DFSDT
│   ├── README.md
│   ├── run_dfs.py                  # One experiment combo
│   ├── run_all_intents.py          # Entrypoint to run all experiment combos
│   ├── utils.py
│   ├── Algorithms/
│   ├── Env/
│   ├── LLM_rank/
│   ├── Model/
│   ├── Prompts/
│   └── Tree/
│
├── LICENSE
└── README.md
```

## Setup

### Prerequisites

- Python 3.12+
- Virtual environment

### Installation

1. Create and activate a virtual environment:

   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Set up your API keys in a `.env` file:
   ```
   OPENAI_API_KEY=your_openai_key
   ANTHROPIC_API_KEY=your_anthropic_key
   OPENROUTER_API_KEY=your_openrouter_key
   ```

## Usage

### Running Package Experiments

To run the package file for different complexity levels:

```bash
cd package_experiment
python experimenter.py --complexity simple  # or intermediate or complex
```

### Running LLM Experiments

To run experiments with various LLMs:

```bash
cd experimentation
python run.py --complexity=intermediate --format=py --model=llama4 --prompt=vanilla
```

For all models:

```bash
cd experimentation
python run_all_models.py
```

### Running the Tree-based DFS Algorithm

Run the DFS tree search for all intents, customers, and models:

```bash
python run_all_intents.py
```

With specific parameters:

```bash
python run_all_intents.py --specific_intent intent_name --specific_model model_name --batch_size 10
```

### Evaluation

Generate evaluation data from trajectories:

```bash
cd evaluation/data_aggregation_and_cleaning
python run.py \
  --output-dir ../evaluation_dfs \
  --base-dir ../../output \
  --gt-dir ../ground_truth_trajectories \
  --mode full
```

### Testing

Run the test suite:

```bash
pytest -v --capture=tee-sys
```

## License

See the [LICENSE](LICENSE) file for details.

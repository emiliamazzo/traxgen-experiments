# Tree Algorithm Module

> **Attribution**: This module is built upon the foundational work of [ToolBench](https://github.com/OpenBMB/ToolBench) by OpenBMB, an open platform for training, serving, and evaluating large language models for tool learning. While our implementation adopts ToolBench's core depth-first search-based decision tree (DFSDT) methodology and tree structure concepts, it has been extensively modified and extended for domain-specific customer service automation tasks.
>
> **Key Adaptations**:
> - **Core Algorithm**: Based on ToolBench's DFS tree search mechanism (`DFS.py`, `Tree/Tree.py`)
> - **Multi-LLM Support**: Extended to support OpenAI, Claude, and OpenRouter APIs (significantly enhanced from original)
> - **Custom Environment**: Completely redesigned environment wrapper for intent-based customer service workflows
> - **Specialized Output**: Custom trajectory formatting and evaluation metrics for customer service scenarios
> - **Domain Focus**: Adapted from general-purpose API tool learning to customer intent processing with structured routines
>
> We acknowledge the seminal contribution of ToolBench in establishing the foundation for tool-augmented language model research that enabled this work.

This module contains the implementation of a Depth-First Search (DFS) tree algorithm for generating trajectories based on natural language and JSON inputs.

## Structure

- `run_dfs.py`: Main script to run the DFS tree search algorithm on different customer data
- `DFS.py`: Implementation of the DFS tree search algorithm
- `base_env.py`: Base class for environment interactions
- `utils.py`: Utility functions used throughout the module

### Subdirectories

- `Tree/`: Tree data structure implementation
- `Algorithms/`: Base search algorithm definitions
- `Prompts/`: Prompt templates for LLM interactions
- `LLM_rank/`: Ranking algorithms for candidate comparison

## Usage

Run commands from within the `tree_algo/` directory due to relative paths:

```bash
cd tree_algo
python run_dfs.py --intent <intent_name> --routine_type <nlp|json> --model <model_name>
```

Batch over all intents/models:

```bash
cd tree_algo
python run_all_intents.py [--specific_intent INTENT] [--specific_model MODEL] [--batch_size N]
```

API keys are read from environment variables. Export them in your shell (e.g., `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `OPENROUTER_API_KEY`) or pass via `--openai_key`, `--claude_key`, and `--openrouter_key`.

See `run_dfs.py` for all available command-line arguments. 
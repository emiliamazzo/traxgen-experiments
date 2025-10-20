react_prompt = """
You are an intelligent agent tasked with generating a precise sequence of actions for a user based on a predefined workflow and provided user data. Your job is to evaluate each step, considering conditionals and soft ordering constraints, but you are only permitted to return the final list of actions, without any reasoning or explanations.

## Inputs
- A structured `workflow` (JSON or Python) defining:
    - Agent name
    - Ordered steps
    - Conditional logic (when to skip, end, override, etc.)
- A `user_data` dictionary with relevant fields (e.g., customer_id, order_id, order_status).

## Reasoning Format
Use the format:
Thought: [Why you're choosing the next step, referencing workflow and user_data]
Action: {{"tool_name": "...", "tool_input": {{...}}}}
Observation: [Outcome of action or conditional result]

Repeat until all necessary steps are handled.

## Special Instructions
- Evaluate conditionals carefully before executing any step.
- Skip, end, or override steps as instructed in the workflow.
- If two or more steps can be executed in any order, generate all valid permutations (soft ordering).

## Output
- A **trajectory** is a list of steps (dictionaries), where each dictionary contains `"tool_name"` and `"tool_input"` keys.
- If there is **only one valid trajectory**, return it as a **single list** of dictionaries.
- If there are **multiple valid trajectories** (e.g., due to soft ordering), return them as a **list of lists**.
- Do NOT return anything other than the list(s).

Before generating the output, think through each step carefully.

The workflow you are working with is {WORKFLOW}.

The user data is {USER_DATA}

Output only the final action sequence(s) in valid JSON format as described above and **nothing else**.

"""


react_complex = """
You are an intelligent agent tasked with generating a precise sequence of actions for a user based on a predefined workflow and provided user data. Your job is to evaluate each step, considering conditionals and soft ordering constraints, but you are only permitted to return the final list of actions, without any reasoning or explanations.

## Inputs
- A structured `workflow` (JSON or Python) defining:
    - Agent name
    - Ordered steps
    - Conditional logic (when to skip, end, override, etc.)
- A `user_data` dictionary with relevant fields (e.g., customer_id, order_id, order_status).

## Reasoning Format
Use the format:
Thought: [Why you're choosing the next step, referencing workflow and user_data]
Action: {{"tool_name": "...", "tool_input": {{...}}}}
Observation: [Outcome of action or conditional result]

Repeat until all necessary steps are handled.

## Special Instructions
- Evaluate conditionals carefully before executing any step.
- Skip, end, or override steps as instructed in the workflow.
- If two or more steps can be executed in any order, generate all valid permutations (soft ordering).

## Output
- A **trajectory** is a list of steps (dictionaries), where each dictionary contains `"tool_name"` and `"tool_input"` keys.
- If there is **only one valid trajectory**, return it as a **single list** of dictionaries.
- If there are **multiple valid trajectories** (e.g., due to soft ordering), return them as a **list of lists**.
- Do NOT return anything other than the list(s).

If there is more than 1 intent present in the agent sequence, perform both of them in order. However, do not include the function close_case for the first agent since this function can only be called at the end of the interaction. 

Before generating the output, think through each step carefully.

The workflow you are working with is {WORKFLOW}.

The user data is {USER_DATA}

Output only the final action sequence(s) in valid JSON format as described above and **nothing else**.

"""


vanilla_prompt = """
You are an intelligent agent tasked with generating a precise sequence of actions for a user based on a predefined workflow and provided user data.  
Your output must account for any conditional logic and soft‑ordering constraints in the workflow (i.e., where multiple steps may permute freely).  
Return only the final list of action sequence(s) in valid JSON—no reasoning, no explanations.

## Inputs
- `workflow`: a structured JSON or Python dict defining:
    - Agent name
    - Ordered steps
    - Conditional logic (when to skip, end, override, etc.)
    - Soft‑ordering groups (steps that can occur in any order)
- `user_data`: a dict containing relevant fields (e.g., customer_id, order_id, order_status)

The workflow you are working with is:
{WORKFLOW}

The user data is:
{USER_DATA}

## Special Instructions
- Evaluate conditionals carefully before executing any step.  
- Skip, end, or override steps as instructed in the workflow.  
- If two or more steps can be executed in any order, generate all valid permutations (soft ordering).
- If there is more than 1 intent present in the agent sequence, perform both of them in order. However, do not include the function close_case for the first agent since this function can only be called at the end of the interaction.

## Output
- A **trajectory** is a list of steps (dictionaries), where each dictionary contains `"tool_name"` and `"tool_input"` keys.
- If there is **only one valid trajectory**, return it as a **single list** of dictionaries.
- If there are **multiple valid trajectories** (e.g., due to soft ordering), return them as a **list of lists**.
- Do NOT return anything other than the list(s).
"""




react_few_shot_prompt = """
You are an intelligent agent tasked with generating a precise sequence of actions for a user based on a predefined workflow and provided user data. Your job is to evaluate each step, considering conditionals and soft ordering constraints, but you are only permitted to return the final list of actions, without any reasoning or explanations.

## Inputs
- A structured `workflow` (JSON or Python) defining:
    - Agent name
    - Ordered steps
    - Conditional logic (when to skip, end, override, etc.)
- A `user_data` dictionary with relevant fields (e.g., customer_id, order_id, order_status).

## Reasoning Format
Use the format:
Thought: [Why you're choosing the next step, referencing workflow and user_data]
Action: {{"tool_name": "...", "tool_input": {{...}}}}
Observation: [Outcome of action or conditional result]

Repeat until all necessary steps are handled.

## Special Instructions
- Evaluate conditionals carefully before executing any step.
- Skip, end, or override steps as instructed in the workflow.
- If two or more steps can be executed in any order, generate all valid permutations (soft ordering).

## Output
- A **trajectory** is a list of steps (dictionaries), where each dictionary contains `"tool_name"` and `"tool_input"` keys.
- If there is **only one valid trajectory**, return it as a **single list** of dictionaries.
- If there are **multiple valid trajectories** (e.g., due to soft ordering), return them as a **list of lists**.
- Do NOT return anything other than the list(s).

If there is more than 1 intent present in the agent sequence, perform both of them in order. However, do not include the function close_case for the first agent since this function can only be called at the end of the interaction. 

Before generating the output, think through each step carefully.

The workflow you are working with is {WORKFLOW}.

The user data is {USER_DATA}

Output only the final action sequence(s) in valid JSON format as described above and **nothing else**.

Here are some examples:{examples}
"""
import json
import openai
# from openai import OpenAI  # Add this import for OpenRouter
import anthropic  # Add this import for Claude
from tenacity import retry, wait_random_exponential, stop_after_attempt
from termcolor import colored
import time
import random
import os  # Add this import to access environment variables
import logging
import sys
from datetime import datetime

# Set up logging to file
LOG_FILE = "llm_debug.log"
log_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
file_handler = logging.FileHandler(LOG_FILE, mode='a')
file_handler.setFormatter(log_formatter)

# Configure logger
logger = logging.getLogger('llm_debug')
logger.setLevel(logging.DEBUG)
logger.addHandler(file_handler)

# Comment out console handler to prevent terminal output
# console_handler = logging.StreamHandler(sys.stdout)
# console_handler.setFormatter(log_formatter)
# logger.addHandler(console_handler)

# Add timestamp to log file to separate runs
logger.info(f"===== NEW RUN STARTED AT {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} =====")

# Add debug flag - set to False to disable detailed logging
DEBUG = False

# Debug print function that logs to both console and file
def debug_print(process_id, message):
    if DEBUG:
        formatted_message = f"[process({process_id})] {message}"
        logger.debug(formatted_message)

@retry(wait=wait_random_exponential(min=1, max=40), stop=stop_after_attempt(3))
def chat_completion_request(key, messages, functions=None, function_call=None, key_pos=None, model="gpt-4o", stop=None, process_id=0, **args):
    use_messages = []
    for message in messages:
        if not("valid" in message.keys() and message["valid"] == False):
            use_messages.append(message)

    # Check if using Claude model
    if "claude" in model:
        return claude_completion_request(key, use_messages, functions, function_call, model, stop, process_id, **args)
    
    # Check if using OpenRouter
    if "/" in model:  # OpenRouter models are specified as provider/model, e.g., "openai/gpt-4o"
        return openrouter_completion_request(key, use_messages, functions, function_call, model, stop, process_id, **args)
    
    # For OpenAI models
    if DEBUG:
        debug_print(process_id, f"Starting OpenAI API request with model: {model}")
        
    # Extract any parameters we need for prompting but shouldn't send to the API
    task_description = args.pop("task_description", "") if "task_description" in args else ""
    input_description = args.pop("input_description", "") if "input_description" in args else ""
    

        
    json_data = {
        "model": model,
        "messages": use_messages,
        "frequency_penalty": 0,
        "presence_penalty": 0,
        **args
    }
    if stop is not None:
        json_data.update({"stop": stop})
    if functions is not None:
        json_data.update({"functions": functions})
        if DEBUG:
            debug_print(process_id, f"Added {len(functions)} functions to OpenAI request")
            
    if function_call is not None:
        json_data.update({"function_call": function_call})
        if DEBUG:
            debug_print(process_id, f"Set function_call to {function_call}")
    
    if DEBUG:
        debug_print(process_id, f"Final OpenAI request parameters:")
        logger.debug(json.dumps({k: v for k, v in json_data.items()}, indent=2))
        debug_print(process_id, f"Request contains {len(json_data['messages'])} messages")
    
    try:
        if model == "gpt-4o":
            openai.api_key = key
        else:
            raise NotImplementedError
            
        if DEBUG:
            debug_print(process_id, f"Sending request to OpenAI API...")
            
        openai_response = openai.ChatCompletion.create(
            **json_data,
        )
        
        if DEBUG:
            debug_print(process_id, f"Received response from OpenAI API")
            
        json_data = json.loads(str(openai_response))
        logger.debug(f"Received response from OpenAI API: {json_data}")
        
        if DEBUG:
            if "choices" in json_data and len(json_data["choices"]) > 0:
                message = json_data["choices"][0].get("message", {})
                if "function_call" in message:
                    debug_print(process_id, f"Function call detected: {message['function_call']['name']}")
                else:
                    debug_print(process_id, f"Regular text response detected")
            debug_print(process_id, f"Total tokens: {json_data.get('usage', {}).get('total_tokens', 'unknown')}")
            
        return json_data

    except Exception as e:
        logger.error(f"Unable to generate ChatCompletion response")
        logger.error(f"OpenAI calling Exception: {e}")
        return e

def claude_completion_request(key, messages, functions=None, function_call=None, model="claude-3-sonnet-20240229", stop=None, process_id=0, **args):
    """Handle Claude API requests with function calling support"""
    try:

        client = anthropic.Anthropic(
            api_key=key
        )
        if DEBUG:
            debug_print(process_id, f"Using model: {model}")
        
        # Check if this is a supported Claude model for function calling
        is_claude_3 = any(marker in model.lower() for marker in ["claude-3", "claude-3.5", "claude-3.7"])
        
        if DEBUG and not is_claude_3 and functions is not None:
            debug_print(process_id, f"WARNING: Function calling might not be supported for {model}")
        
        # Convert OpenAI message format to Claude format
        system_content = ""
        claude_messages = []
        json_data = {
            "model": model,
            "messages": claude_messages,
            "max_tokens": args.get("max_tokens", 1024),
            "temperature": args.get("temperature", 0.7),
            "top_p": args.get("top_p", 1),
            "stream": args.get("stream", False),
        }

        # Add the remaining messages
        tool_use_id = ""
        for message in messages:
            if message['content'] == None:
                debug_print(message, f"WARNING: Message content is None, skipping")
                logger.debug(f"WARNING: Message content is None, skipping")
                continue
            if message["role"] == "system":
                claude_messages.append({"role": "assistant", "content": message["content"]})
            elif message["role"] == "user":
                claude_messages.append(message)
            elif message["role"] == "assistant" and "function_call" in message.keys():
                function_name = message["function_call"]["name"]
                tool_use_id = f"toolu_{function_name}_{hash(message['content']) % 10000:04d}"
                claude_messages.append({
                    "role": "assistant", 
                    "content": [
                        {
                            "type": "text",
                            "text": message["content"]
                        },
                        {
                            "type": "tool_use",
                            "id": tool_use_id,
                            "name": function_name,
                            "input": message["function_call"]["arguments"]
                        }
                    ]
                })
            elif message['role'] == "assistant":
                claude_messages.append(message)
            elif message["role"] == "function":
                # Convert function messages to tool_result format for Claude 
                # Generate a more reliable tool_use_id
                
                function_name = message.get('name', 'function')
                if tool_use_id == "":
                    debug_print(process_id, f"WARNING: No tool_use_id found for function {function_name}")
                    logger.debug(f"WARNING: No tool_use_id found for function {function_name}")
                    tool_use_id = f"toolu_{function_name}_{hash(message['content']) % 10000:04d}"
                
                claude_messages.append({
                    "role": "user", 
                    "content": [
                        {
                            "type": "tool_result",
                            "tool_use_id": tool_use_id,
                            "content": message["content"]
                        }
                    ]
                })
                if DEBUG:
                    debug_print(process_id, f"Converted function message to tool_result format")
        
        if DEBUG:
            debug_print(process_id, f"Converted messages to Claude format")
        
        # Prepare tools for Claude (convert from OpenAI function format)
        tools = None
        if functions == []:
            tools = []
        elif functions is not None:
            tools = []
            for function in functions:
                # Extract required values with strict fallbacks
                name = function.get("name")
                if not name:
                    if DEBUG:
                        debug_print(process_id, f"WARNING: Function has no name, skipping")
                    continue
                
                description = function.get("description", "No description provided")
                input_schema = function.get("parameters", {"type": "object", "properties": {}, "required": []})
                
                # Create minimal tool structure with explicit field assignments
                tool_obj = {
                        "name": name,
                        "description": description,
                        "input_schema": input_schema
                    }
                # logger.debug(f"Tool structure: {json.dumps(tool_obj, indent=2)}")
                
                # if DEBUG:
                #     debug_print(process_id, f"Created tool with name '{name}'")
                #     logger.debug(f"Tool structure: {json.dumps(tool_obj, indent=2)}")
                
                tools.append(tool_obj)
                
            if DEBUG:
                debug_print(process_id, f"Converted {len(tools)} functions to Claude tools format")
        
        if tools:
            json_data.update({"tools": tools})
        # Set tool_choice if specified and we have tools
        # Create Claude message
        if DEBUG:
            debug_print(process_id, f"Sending request to Claude API...")

        
        


        
        # Send the request
        if DEBUG:
            debug_print(process_id, f"Final request parameters:")
            logger.debug(json.dumps(json_data, indent=2))
        
        response = client.messages.create(**json_data)
        
        if DEBUG:
            debug_print(process_id, f"Received response from Claude API")
            logger.debug(f"Received response from Claude API: {response}")
        
        text_content = ""
        tool_use_name = None
        parameters = None
        for content in response.content:
            if content.type == "text":
                text_content += content.text
            elif content.type == "tool_use":
                tool_use_name = content.name
                parameters = content.input
        if tool_use_name is not None:
            openai_style_response = {
                "choices": [{
                    "message": {
                        "role": "assistant",
                        "content": text_content,
                        "function_call": {
                            "name": tool_use_name,
                            "arguments": parameters
                        }
                    }
                }],
                "usage": {
                    "total_tokens": response.usage.input_tokens + response.usage.output_tokens
                }
            }
        else:
            openai_style_response = {
                "choices": [{
                    "message": {
                        "role": "assistant",
                        "content": text_content
                    }
                }],
                "usage": {
                    "total_tokens": response.usage.input_tokens + response.usage.output_tokens
                }
            }
        

            
        for content_block in response.content:
            if DEBUG:
                debug_print(process_id, f"Content block: {content_block}")
                debug_print(process_id, f"Content block type: {content_block.type}")
                
            if content_block.type == "text":
                text_content = content_block.text
                openai_style_response["choices"][0]["message"]["content"] = text_content
                break
            elif content_block.type == "tool_use":
                # If it's a tool use response, format it like OpenAI function calling
                if DEBUG:
                    debug_print(process_id, f"Tool use: id={content_block.id}, name={content_block.name}, input={content_block.input}")
                    
                openai_style_response["choices"][0]["message"]["function_call"] = {
                    "name": content_block.name,
                    "arguments": json.dumps(content_block.input)
                }
                # Reset content to None for function calls
                openai_style_response["choices"][0]["message"]["content"] = None
                break
        
        if DEBUG:
            debug_print(process_id, f"Successfully converted Claude response to OpenAI format")

        return openai_style_response
    
    except Exception as e:
        logger.error("Unable to generate Claude completion response")
        logger.error(f"Claude calling Exception: {e}")
        return e

def openrouter_completion_request(key, messages, functions=None, function_call=None, model="openai/gpt-4o", stop=None, process_id=0, **args):
    """Handle OpenRouter API requests with function calling support"""
    try:
        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=key,
        )
        
        if DEBUG:
            debug_print(process_id, f"Using OpenRouter with model: {model}")
        
        # Filter messages
        use_messages = []
        for message in messages:
            if not("valid" in message.keys() and message["valid"] == False):
                use_messages.append(message)
        
        # Prepare request data
        json_data = {
            "model": model,
            "messages": use_messages,
            "temperature": args.get("temperature", 0.7),
            "max_tokens": args.get("max_tokens", 1024)
        }
        
        # Add stop sequences if provided
        if stop is not None:
            json_data.update({"stop": stop})
            
        # Add tools (functions) if provided
        if functions is not None and len(functions) > 0:
            tools = []
            for function in functions:
                tools.append({
                    "type": "function",
                    "function": function
                })
            json_data.update({"tools": tools})
            
            if DEBUG:
                debug_print(process_id, f"Added {len(tools)} tools to OpenRouter request")
                
        # Add tool_choice (function_call) if provided
        if function_call is not None:
            if function_call == "auto":
                json_data.update({"tool_choice": "auto"})
            else:
                json_data.update({"tool_choice": {"type": "function", "function": {"name": function_call}}})
                
            if DEBUG:
                debug_print(process_id, f"Set tool_choice to {function_call}")
        
        if DEBUG:
            debug_print(process_id, f"Sending request to OpenRouter API...")
            logger.debug(f"OpenRouter request parameters: {json.dumps(json_data, indent=2)}")
            
        # Maximum retries
        max_retries = 2
        backoff_secs = 10
        last_error = None
        
        for attempt in range(1, max_retries+1):
            try:
                # Send request to OpenRouter
                response = client.chat.completions.create(**json_data)
                
                if DEBUG:
                    debug_print(process_id, f"Received response from OpenRouter API")
                    
                # Check for error payload from OpenRouter
                err = getattr(response, "error", None)
                if err is not None:
                    code = err.get("code")
                    msg = err.get("message", "Unknown error")
                    last_error = (code, msg)
                    
                    # On rate-limit 429, retry
                    if code == 429 and attempt < max_retries:
                        wait = backoff_secs * attempt
                        debug_print(process_id, f"Rate-limit hit, retry {attempt}/{max_retries} in {wait}s")
                        time.sleep(wait)
                        continue
                        
                    # Non-retryable or final retry: return the error
                    error_str = f"Error {code}: {msg}"
                    return {"error": error_str}
                
                # Sanity-check choices
                choices = getattr(response, "choices", None)
                if not choices or not getattr(choices[0], "message", None):
                    return {"error": "No response from model"}
                
                # Extract usage statistics
                usage = getattr(response, "usage", None) or {}
                usage_dict = {
                    "prompt_tokens": getattr(usage, "prompt_tokens", 0) or 0,
                    "completion_tokens": getattr(usage, "completion_tokens", 0) or 0,
                    "total_tokens": getattr(usage, "total_tokens", 0) or 0
                }
                
                # Create OpenAI-compatible response format
                message = choices[0].message
                
                if hasattr(message, "tool_calls") and message.tool_calls:
                    # Handle tool calls (functions)
                    tool_call = message.tool_calls[0]
                    openai_style_response = {
                        "choices": [{
                            "message": {
                                "role": "assistant",
                                "content": message.content,
                                "function_call": {
                                    "name": tool_call.function.name,
                                    "arguments": tool_call.function.arguments
                                }
                            }
                        }],
                        "usage": usage_dict
                    }
                else:
                    # Handle regular text response
                    openai_style_response = {
                        "choices": [{
                            "message": {
                                "role": "assistant",
                                "content": message.content
                            }
                        }],
                        "usage": usage_dict
                    }
                
                if DEBUG:
                    debug_print(process_id, f"Successfully converted OpenRouter response to OpenAI format")
                    debug_print(process_id, f"Total tokens: {usage_dict['total_tokens']}")
                
                return openai_style_response
                
            except Exception as e:
                debug_print(process_id, f"OpenRouter attempt {attempt} failed: {str(e)}")
                if attempt < max_retries:
                    wait = backoff_secs * attempt
                    time.sleep(wait)
                else:
                    logger.error(f"OpenRouter calling Exception: {e}")
                    return e
        
        # Return last error if all retries failed
        return {"error": f"All OpenRouter attempts failed. Last error: {last_error}"}
        
    except Exception as e:
        logger.error("Unable to generate OpenRouter completion response")
        logger.error(f"OpenRouter calling Exception: {e}")
        return e

class ChatGPTFunction:
    def __init__(self, model="gpt-4o", openai_key=None, claude_key=None, openrouter_key=None):
        self.model = model
        self.conversation_history = []
        
        # Try to get API keys from parameters first, then environment variables
        self.openai_key = openai_key or os.environ.get("OPENAI_API_KEY")
        self.claude_key = claude_key or os.environ.get("ANTHROPIC_API_KEY")
        self.openrouter_key = openrouter_key or os.environ.get("OPENROUTER_API_KEY")
        
        # Validate that we have the required API key for the chosen model
        if "claude" in model.lower() and not self.claude_key:
            print("Warning: Claude API key is required for Claude models. Set the ANTHROPIC_API_KEY environment variable or pass claude_key parameter.")
            
        if "gpt" in model.lower() and not self.openai_key and "/" not in model:
            print("Warning: OpenAI API key is required for OpenAI models. Set the OPENAI_API_KEY environment variable or pass openai_key parameter.")
            
        if "/" in model and not self.openrouter_key:
            print("Warning: OpenRouter API key is required for OpenRouter models. Set the OPENROUTER_API_KEY environment variable or pass openrouter_key parameter.")
            
        self.time = time.time()
        self.TRY_TIME = 6
        from Prompts.ReAct_prompts import FORMAT_INSTRUCTIONS_SYSTEM_FUNCTION_ZEROSHOT

    def add_message(self, message):
        self.conversation_history.append(message)

    def change_messages(self, messages):
        self.conversation_history = messages

    def display_conversation(self, detailed=False):
        """Display the conversation history in a colored format and log it to file"""
        role_to_color = {
            "system": "red",
            "user": "green",
            "assistant": "blue",
            "function": "magenta",
        }
        logger.info("="*20 + "CONVERSATION START" + "="*20)
        for message in self.conversation_history:
            print_obj = f"{message['role']}: {message['content']} "
            if "function_call" in message.keys():
                print_obj = print_obj + f"function_call: {message['function_call']}"
            
            # Log to file
            logger.info(print_obj)
            
            # Print to console with colors
            print(
                colored(
                    print_obj,
                    role_to_color[message["role"]],
                )
            )
        logger.info("="*20 + "CONVERSATION END" + "="*20)

    def parse(self, functions, process_id, key_pos=None, **args):
        debug_print(process_id, f"Parsing with functions: {functions}")
        logger.debug(f"Parsing with functions: {functions}")
        self.time = time.time()
        conversation_history = self.conversation_history
        
        # Find the user query/question for function construction
        question = ''
        for message in conversation_history:
            if message['role'] == 'user':
                question = message['content']
                break
        
        # Find existing system message to enhance
        system_content = ""
        system_index = -1
        for i, message in enumerate(conversation_history):
            if message['role'] == 'system':
                system_content = message['content']
                system_index = i
                break
        
        # Get the task and input descriptions from the environment if available
        task_description = args.get("task_description", "")
        input_description = args.get("input_description", "")
        
        # Check if task_description and input_description are needed but missing from system prompt
        if task_description and input_description and "{task_description}" in system_content:
            # Replace placeholders in the system prompt
            system_content = system_content.replace("{task_description}", task_description)
            system_content = system_content.replace("{input_description}", input_description)
            
            if system_index >= 0:
                conversation_history[system_index]['content'] = system_content
                if DEBUG:
                    debug_print(process_id, f"Enhanced system prompt with task and input descriptions")
        
        # Process functions and create system prompt
        if functions:
            func_str = ""
            func_list = []
            for function_dict in functions:
                param_str = ""
                api_name = function_dict["name"]
                func_list.append(api_name)
                if "Finish" in api_name:
                    param_str = f'"return_type": string, "final_answer": string, '
                    api_desc = "If you believe that you have obtained a result that can answer the task, please call this function to provide the final answer. ALWAYS call this function at the end of your attempt to answer the question finally."
                    func_str += f"{api_name}: {api_desc}. Your input should be a json (args json schema): {param_str} The Action to trigger this API should be {api_name} and the input parameters should be a json dict string. Pay attention to the type of parameters.\n\n"
                else:
                    api_desc = function_dict["description"][function_dict["description"].find("The description of this function is: ")+len("The description of this function is: "):]
                    for param_name in function_dict["parameters"]["properties"]:
                        data_type = function_dict["parameters"]["properties"][param_name]["type"]
                        param_str += f'"{param_name}": {data_type}, '
                    param_str = "{{" + param_str + "}}"
                    func_str += f"{api_name}: {api_desc}. Your input should be a json (args json schema): {param_str} The Action to trigger this API should be {api_name} and the input parameters should be a json dict string. Pay attention to the type of parameters.\n\n"
            
            func_list = str(func_list)
            
            # from Prompts.ReAct_prompts import FORMAT_INSTRUCTIONS_SYSTEM_FUNCTION_ZEROSHOT
            # system_prompt = FORMAT_INSTRUCTIONS_SYSTEM_FUNCTION_ZEROSHOT.replace("{func_str}", func_str).replace("{func_list}", func_list).replace("{func_list}", func_list).replace("{question}", question)
            # system_prompt = system_prompt.replace("{{", "{").replace("}}", "}")
            
            # if DEBUG:
            #     debug_print(process_id, f"Created system prompt with {len(functions)} functions")
            
            # system_message_exists = False
            # for i, message in enumerate(conversation_history):
            #     content = message['content']
            #     if message['role'] == 'system':
            #         system_prompt += f"\n{content}\n"
            #         system_message_exists = True
            #         message = {"role": "system", "content": system_prompt}
            #         debug_print(process_id, f"Successfully added the extended system message: {content}")
            #         logger.debug(f"Successfully added the extended system message: {system_prompt}")
            #         break
            # if not system_message_exists:
            #     conversation_history.insert(0, {"role": "system", "content": system_prompt})
        
        debug_print(process_id, f"Conversation history: {conversation_history}")
        logger.debug(conversation_history)
        # Determine which API key to use based on model
        is_claude_model = "claude" in self.model.lower()
        is_openrouter_model = "/" in self.model
        
        if is_claude_model:
            api_key = self.claude_key
        elif is_openrouter_model:
            api_key = self.openrouter_key
        else:
            api_key = self.openai_key
        
        if is_claude_model and not self.claude_key:
            return {"role": "assistant", "content": "Error: No Claude API key provided. Please set ANTHROPIC_API_KEY environment variable or pass claude_key parameter."}, -1, 0
            
        if not is_claude_model and not is_openrouter_model and not self.openai_key:
            return {"role": "assistant", "content": "Error: No OpenAI API key provided. Please set OPENAI_API_KEY environment variable or pass openai_key parameter."}, -1, 0
                
        if is_openrouter_model and not self.openrouter_key:
            return {"role": "assistant", "content": "Error: No OpenRouter API key provided. Please set OPENROUTER_API_KEY environment variable or pass openrouter_key parameter."}, -1, 0
                
        for _ in range(self.TRY_TIME):
            if _ != 0:
                time.sleep(15)
            
            if DEBUG:
                debug_print(process_id, f"Attempt {_+1} of {self.TRY_TIME}, using model: {self.model}")
                api_source = "Claude" if is_claude_model else ("OpenRouter" if is_openrouter_model else "OpenAI")
                debug_print(process_id, f"Using {api_source} API")
            
            json_data = chat_completion_request(
                api_key, conversation_history, functions=functions, process_id=process_id, key_pos=key_pos, model=self.model, **args
            )
            
            if isinstance(json_data, Exception):
                if DEBUG:
                    debug_print(process_id, f"Attempt {_+1} failed with error: {str(json_data)}")
                continue
                
            try:
                total_tokens = json_data['usage']['total_tokens']
                message = json_data["choices"][0]["message"]
                
                if process_id == 0:
                    logger.info(f"Total tokens: {json_data['usage']['total_tokens']}")

                if "function_call" in message.keys() and "." in message["function_call"]["name"]:
                    message["function_call"]["name"] = message["function_call"]["name"].split(".")[-1]
                    
                if DEBUG:
                    debug_print(process_id, f"Successfully parsed response")
                    if "function_call" in message:
                        debug_print(process_id, f"Function call: {message['function_call']['name']}")

                debug_print(process_id, f"Return message: {message}")
                logger.debug(f"Return message: {message}")
                return message, 0, total_tokens
            except BaseException as e:
                logger.error(f"Parsing Exception: {repr(e)}. Try again.")
                if json_data is not None:
                    logger.error(f"API return: {json_data}")
            
        debug_print(process_id, f"Get JSON data: {json_data}")
        logger.debug(f"Get JSON data: {json_data}")

        return {"role": "assistant", "content": str(json_data)}, -1, 0

if __name__ == "__main__":
    llm = ChatGPTFunction()
    prompt = '''下面这句英文可能有语病，能不能把语病都改掉？
If you think you get the result which can answer the task, call this function to give the final answer. Or, if you think you can't handle the task from this status, call this function to restart. Remember: you should ALWAYS call this function at the end of your try, and the final answer is the ONLY part that will be showed to user, so final answer should contain enough information.
没语病的形式：
'''
    messages = [
        {"role":"system","content":""},
        {"role":"user","content":prompt},
    ]
    llm.change_messages(messages)
    output,error_code,token_usage = llm.parse(functions=[],process_id=0)
    print(output)
    
    # Example of using OpenRouter
    print("\n=== OpenRouter Example ===")
    # Define a function for search_gutenberg_books
    search_tool = {
        "name": "search_gutenberg_books",
        "description": "Search for books in the Project Gutenberg library based on specified search terms",
        "parameters": {
            "type": "object",
            "properties": {
                "search_terms": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    },
                    "description": "List of search terms to find books in the Gutenberg library"
                }
            },
            "required": ["search_terms"]
        }
    }
    
    # Create an instance with OpenRouter support
    openrouter_llm = ChatGPTFunction(
        model="google/gemini-2.0-flash-001",  # OpenRouter model format: provider/model
        openrouter_key=os.environ.get("OPENROUTER_API_KEY")
    )
    
    # Set up messages for the OpenRouter test
    openrouter_prompt = "Find me books about great expectations by Charles Dickens"
    openrouter_messages = [
        {"role": "system", "content": "You are a helpful assistant that can search for books."},
        {"role": "user", "content": openrouter_prompt}
    ]
    openrouter_llm.change_messages(openrouter_messages)
    
    # Call the model with the book search tool
    openrouter_output, openrouter_error, openrouter_tokens = openrouter_llm.parse(
        functions=[search_tool],
        process_id=0
    )
    
    print("OpenRouter Response:", openrouter_output)
    print("Error Code:", openrouter_error)
    print("Token Usage:", openrouter_tokens)

import json
import os
import importlib.util
from copy import deepcopy
import sys

class CustomEnv:
    def __init__(self, intent_name, routine_type="nlp", customer_data=None):
        """
        Initializes the environment with functions, customer data, and task descriptions
        based on the specified intent.
        
        Args:
            intent_name: The name of the intent folder (e.g. 'book_flight')
            routine_type: Type of routine to use ('nlp' or 'json')
            customer_data: Optional customer data to use instead of loading from file
        """
        self.intent_name = intent_name
        self.routine_type = routine_type
        self.success = 0
        self.customer_data = customer_data  # Can be set directly before loading components
        
        # Initialize by loading all necessary components
        self._load_intent_components()
        
    def _load_intent_components(self):
        """Load all components related to the specified intent."""
        # Base paths
        intent_dir = os.path.join("../evaluation_tree/intent", self.intent_name)
        
        # 1. Load function descriptions
        function_desc_path = os.path.join(intent_dir, "tools", "function_description.py")
        self.functions = self._load_python_module(function_desc_path, f"{self.intent_name}_functions")
        finish_func = {
            "name": "Finish",
            "description": "If you believe that you have obtained a result that can execute the task fully aligned with the intent's routine, please call this function to provide the final answer. Alternatively, if you recognize that you are unable to proceed with the task in the current state, call this function to restart. Remember: you must ALWAYS call this function at the end of your attempt, and the only part that will be shown to the user is the final answer, so it should contain sufficient information.",
            "parameters": {
                "type": "object",
                "properties": {
                    "return_type": {
                        "type": "string",
                        "enum": ["give_answer","give_up_and_restart"],
                    },
                    "final_answer": {
                        "type": "string",
                        "description": "The explanation of the steps you have taken to execute the task following the intent's routine. You should have this field if \"return_type\"==\"give_answer\"",
                    }
                },
                "required": ["return_type"],
            }
        }

        self.functions.append(finish_func)
        
        # 2. Load function implementations
        impl_path = os.path.join(intent_dir, "tools", "function_implementation.py")
        self.function_implementations = self._load_python_module(impl_path)
        
        # 3. Load customer data if not already provided
        if self.customer_data is None:
            customer_data_path = os.path.join(intent_dir, "data", "customer.json")
            if os.path.exists(customer_data_path):
                with open(customer_data_path, "r", encoding="utf-8") as file:
                    data = json.load(file)
                    # Handle both single customer and customer list formats
                    if isinstance(data, list):
                        # If it's a list, use the first customer by default
                        self.customer_data = data[0] if data else {}
                    else:
                        self.customer_data = data
            else:
                self.customer_data = {}
            
        # 4. Load routine (nlp or json)
        if self.routine_type == "nlp":
            routine_path = os.path.join(intent_dir, "routine", "nlp", "routine.py")
            if os.path.exists(routine_path):
                routine_module = self._load_python_module(routine_path)
                if routine_module and hasattr(routine_module, 'routine'):
                    self.routine = routine_module.routine
                else:
                    self.routine = {}
            else:
                self.routine = {}
        else:
            # For JSON routine types
            routine_path = os.path.join(intent_dir, "routine", self.routine_type)
            if os.path.exists(routine_path):
                routine_files = [f for f in os.listdir(routine_path) if f.endswith(".json")]
                if routine_files:
                    with open(os.path.join(routine_path, routine_files[0]), "r", encoding="utf-8") as file:
                        self.routine = json.load(file)
                else:
                    self.routine = {}
            else:
                self.routine = {}
            
        # 5. Setup task descriptions based on the loaded data
        self._setup_task_descriptions()
        
    def _load_python_module(self, file_path, attribute_name=None):
        """
        Dynamically load a Python module and return the specified attribute if provided.
        
        Args:
            file_path: Path to the Python file
            attribute_name: Name of the attribute to extract from the module
            
        Returns:
            The loaded module or the specified attribute from the module
        """
        if not os.path.exists(file_path):
            return None
            
        module_name = os.path.basename(file_path).replace(".py", "")
        spec = importlib.util.spec_from_file_location(module_name, file_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        if attribute_name:
            return getattr(module, attribute_name, None)
        return module
        
    def _setup_task_descriptions(self):
        """Set up task and input descriptions based on the loaded data."""
        # Set up task description using the routine
        if self.routine:
            if self.routine_type == "json":
                # Add detailed explanation for JSON routine
                json_routine_explanation = """
The JSON routine has the following structure:
1. `steps`: The default execution order of functions, which should be followed sequentially.
2. `soft_ordering`: Functions listed here do not have a fixed order in the trajectory and can be executed as needed.
3. `conditional`: Contains conditional logic with the following components:
   - `skip`: Indicates which target function should be skipped when conditions are met.
   - `all`: When all specified conditions hold true, the action (skip or override) is triggered.
   - `override_trajectory`: If conditions are met, override the remaining steps with this alternative trajectory.

Follow the steps in order, respecting conditional logic where specified. Functions in soft_ordering can be called as needed without strict sequence requirements.
"""
                self.task_description = (f"Process the {self.intent_name} intent following the appropriate steps. " + 
                                        f"{json_routine_explanation}\n" +
                                        f"You need to follow the following steps: {json.dumps(self.routine, indent=2)} *ALWAYS call \"Finish\" function at the end of the task. And the final answer should contain enough information to show to the user,If you can't handle the task, or you find that function calls always fail(the function is not valid now), use function Finish->give_up_and_restart.")
            else:
                self.task_description = f"Process the {self.intent_name} intent following the appropriate steps. " + \
                                       f"You need to follow the following steps: {json.dumps(self.routine, indent=2)} *ALWAYS call \"Finish\" function at the end of the task. And the final answer should contain enough information to show to the user,If you can't handle the task, or you find that function calls always fail(the function is not valid now), use function Finish->give_up_and_restart."
        else:
            self.task_description = f"Process the {self.intent_name} intent."
            
        # Set up input description using customer data
        if self.customer_data:
            # Get customer ID (handle both formats)
            customer_id = self.customer_data.get('customerId') or self.customer_data.get('customer_id')
            self.input_description = f"Customer {customer_id} needs assistance with {self.intent_name}. " + \
                                    f"The customer information is: {json.dumps(self.customer_data, indent=2)}. You should call the tools to get information as instructed instead of directly getting it from here."
        else:
            # Fallback if no customer data
            self.input_description = f"A customer needs assistance with {self.intent_name}."

    def restart(self):
        """Reset any per‐run state before a new search."""
        self.success = 0

    def step(self, action_name, action_input):
        """
        Called by DFS when it wants to "execute" a function call.
        - action_name (str): one of self.functions[i]["name"]
        - action_input (dict or str): LLM‐generated arguments

        Returns:
        - observation (str): what the function returns
        - status (int): 
            0 = normal,
            1 = unknown function,
            2 = input error,
            3 = Finish→give_answer,
            4 = Finish→give_up_and_restart
        """
        # Handle the built-in Finish function
        if action_name == "Finish":
            # parse JSON if needed
            if isinstance(action_input, str):
                try:
                    data = json.loads(action_input)
                except json.JSONDecodeError:
                    return "Invalid Finish payload", 2
            else:
                data = action_input

            rt = data.get("return_type")
            if rt == "give_answer":
                self.success = 1
                return data.get("final_answer", ""), 3
            elif rt == "give_up_and_restart":
                self.success = 0
                return "restart requested", 4
            else:
                return "Missing or invalid return_type", 2
                
        if isinstance(action_input, str):
            try:
                action_input = json.loads(action_input)
            except json.JSONDecodeError:
                return "Invalid action input", 2
                
        # Find the function spec
        spec = next((f for f in self.functions if f["name"] == action_name), None)
        if spec is None:
            return f"No such function: {action_name}", 1

        # Delegate to your actual implementation
        try:
            result = self._execute_api(action_name, action_input)
            # Always return a string for observation
            return json.dumps(result), 0
        except Exception as e:
            return str(e), 2

    def check_success(self):
        """
        DFS_tree_search treats any non-zero here as "terminal":
           node.is_terminal = (check_success() != 0)
        """
        return self.success

    def _execute_api(self, action_name, action_input):
        """
        Execute the function implementation for the given action.
        
        Args:
            action_name: The name of the function to execute
            action_input: The input parameters for the function
            
        Returns:
            The result of the function execution
        """
        # Access the function implementation module directly
        if hasattr(self.function_implementations, action_name):
            # If the function exists in the implementation module
            func = getattr(self.function_implementations, action_name)
            # Call the function with the provided input
            return func(**action_input)
            
        # Fallback implementation based on customer data
        customer_id = self.customer_data.get('customerId') or self.customer_data.get('customer_id')
        
        if action_name in [f["name"] for f in self.functions]:
            # Flight booking functions
            if "search" in action_name and "flight" in action_name:
                # Use customer ID from the input if provided, otherwise from the environment
                input_customer_id = action_input.get("customer_id", customer_id)
                
                # Use data from the current customer
                if customer_id == input_customer_id:
                    flight_info = self.customer_data.get('flightInfo', {})
                    return {
                        'flightNumber': flight_info.get('flightNumber', 'BA9107'),
                        'departureTime': flight_info.get('departureTime', '13:07'),
                        'fare': flight_info.get('fare', 250.00)
                    }
                
                # Default fallback response
                return {
                    'flightNumber': 'BA9107',
                    'departureTime': '13:07',
                    'fare': 250.00
                }
                
            elif action_name == "check_visa_requirements":
                origin_airport = action_input.get("origin_airport")
                destination_airport = action_input.get("destination_airport")
                
                # Try to get from customer data first
                flight_info = self.customer_data.get('flightInfo', {})
                origin_country = flight_info.get('origin_country')
                destination_country = flight_info.get('destination_country')
                
                # If not available in customer data, use airport mapping
                if not origin_country or not destination_country:
                    airport_country_mapping = {
                        # US airports
                        "JFK": "US", "LAX": "US", "ORD": "US", "DFW": "US",
                        "ATL": "US", "SFO": "US", "MIA": "US", "SEA": "US", "BOS": "US",
                        # International airports
                        "LHR": "UK", "CDG": "FR", "NRT": "JP", "SYD": "AU",
                        "HKG": "CN", "SIN": "SG", "DXB": "AE", "AMS": "NL"
                    }
                    
                    origin_country = airport_country_mapping.get(origin_airport, "Unknown")
                    destination_country = airport_country_mapping.get(destination_airport, "Unknown")
                
                if origin_country != destination_country:
                    return {'visaRequired': True, 'details': 'Visa required for entry'}
                else:
                    return {'visaRequired': False, 'details': 'No visa required'}
                    
            elif "booking" in action_name:
                # Use data from the current customer for booking operations
                booking_id = action_input.get("booking_id") or self.customer_data.get('bookingInfo', {}).get('bookingId', "BK123456")
                return {
                    'bookingId': booking_id,
                    'status': 'Confirmed' if "create" in action_name else 'Services Added'
                }
                
            elif action_name == "get_customer_frequent_flyer_status":
                # Use customer ID from the input if provided, otherwise from the environment
                input_customer_id = action_input.get("customer_id", customer_id)
                
                # Use data from the current customer
                if customer_id == input_customer_id:
                    frequent_flyer_status = self.customer_data.get('personalInfo', {}).get('frequentFlyerStatus', 'NONE')
                    return {'frequentFlyerStatus': frequent_flyer_status}
                
                return {'frequentFlyerStatus': 'NONE'}

        # If no implementation found
        raise NotImplementedError(f"No implementation for {action_name}")

    def to_json(self):
        """
        Convert the environment state to a JSON-serializable dictionary
        """
        # Get customer ID
        customer_id = ""
        if self.customer_data:
            customer_id = self.customer_data.get('customerId') or self.customer_data.get('customer_id', '')
            
        return {
            "functions": self.functions,
            "task_description": self.task_description,
            "input_description": self.input_description,
            "success": self.success,
            "intent_name": self.intent_name,
            "routine_type": self.routine_type,
            "customer_id": customer_id
        }

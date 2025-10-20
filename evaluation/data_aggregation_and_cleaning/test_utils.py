import os
import json
import re
import pytest
import pandas as pd
from pathlib import Path
import tempfile
import shutil
import unittest
import ast
from typing import List, Tuple, Any, Dict
import utils as tu  

class TestComputeAverageSumFromLists(unittest.TestCase):
    def test_avg_and_sum(self):
        df = pd.DataFrame({
            "routine": ["r1","r2","r3"],
            "col1": [[1,2,3],[],[5.5]],
            "col2": [[10, 20], [0], None]
        })
        # Test AVG
        out = tu.compute_average_sum_from_lists(df, type_calculation="avg", table_type=None, base_output_dir = '../../output', testing_mode = True)
        self.assertAlmostEqual(out.loc[0,"col1"], 2.00)
        self.assertTrue(pd.isna(out.loc[1,"col1"]))
        self.assertAlmostEqual(out.loc[2,"col1"], 5.50)
        self.assertAlmostEqual(out.loc[0,"col2"], 15.00)

        # Test SUM
        out2 = tu.compute_average_sum_from_lists(df, type_calculation="sum", table_type=None, base_output_dir = '../../output', testing_mode = True)
        self.assertAlmostEqual(out2.loc[0,"col1"], 6.00)
        self.assertTrue(pd.isna(out2.loc[1,"col1"]))
        self.assertAlmostEqual(out2.loc[2,"col1"], 5.50)
        self.assertAlmostEqual(out2.loc[0,"col2"], 30.00)

class TestJsonExtractionAndBalancing(unittest.TestCase):
    def test_extract_and_balance_helpers(self):
        s = '{"a":1} garbage {"b":2}'
        self.assertEqual(tu._extract_json_objects(s), ['{"a":1}', '{"b":2}'])

        self.assertEqual(tu._extract_arrays("garbage [1,2] garbage [3]"), ["[1,2]", "[3]"])

        # bracket balancing
        self.assertEqual(tu.balance_brackets("[1,2"), "[1,2]")
        self.assertEqual(tu.balance_brackets("[{1,2"), "[{1,2}]")
        self.assertEqual(tu.balance_brackets("[{{{{1, 2}}]"), "[{{{{1, 2}}}}]")
        self.assertEqual(tu.balance_brackets("[{1, 2}}}}}}}"), "[{1, 2}]")
        self.assertEqual(tu.balance_brackets("[{1, 2]}"), "[{1, 2}]")
  

#### TESTING LOAD METRIC WIDE FN

class TestLoadMetricWide(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp()
        structure = {
            "simple_routines/json/gpt4.1/trajectory.json": [
                {
                    "customer_id": 1,
                    "trajectory": [
                        {"tool_name": "ask_for_order_id", "tool_input": {}},
                        {"tool_name": "get_order_status", "tool_input": {"order_id": 90019}},
                        {"tool_name": "return_order_status", "tool_input": {"order_status": "Processing"}},
                        {"tool_name": "close_case", "tool_input": {"order_id": 90019}}
                    ],
                    "agent_sequence": "check_order_status"
                },
                {
                    "customer_id": 2,
                    "trajectory": [
                        {"tool_name": "ask_for_order_id", "tool_input": {}},
                        {"tool_name": "get_order_status", "tool_input": {"order_id": 90020}},
                        {"tool_name": "return_order_status", "tool_input": {"order_status": "Shipped"}},
                        {"tool_name": "close_case", "tool_input": {"order_id": 90020}}
                    ],
                    "agent_sequence": "check_order_status"
                }
            ],
            "intermediate_routines/json/llama/trajectory.json": {
                "3": {
                    "trajectory": [
                        {"tool_name": "get_employment_details", "tool_input": {"employee_id": 2688358}},
                        {"tool_name": "validate_address", "tool_input": {"address": "654 Elm Dr, Denver, CO 80202"}},
                        {"tool_name": "update_employee_address", "tool_input": {"employee_id": 2688358, "address": "654 Elm Dr, Denver, CO 80202"}},
                        {"tool_name": "notify_payroll", "tool_input": {"employee_id": 2688358}},
                        {"tool_name": "check_contact_info", "tool_input": {"employee_id": 2688358}},
                        {"tool_name": "update_contact_info", "tool_input": {"employee_id": 2688358, "new_phone": 4092452857}},
                        {"tool_name": "complete_case", "tool_input": {"employee_id": 2688358}}
                    ],
                    "agent_sequence": "update_address"
                },
                "4": {
                    "trajectory": [
                        {"tool_name": "get_employment_details", "tool_input": {"employee_id": 2688360}},
                        {"tool_name": "validate_address", "tool_input": {"address": "789 Pine St, Miami, FL 33101"}},
                        {"tool_name": "update_employee_address", "tool_input": {"employee_id": 2688360, "address": "789 Pine St, Miami, FL 33101"}},
                        {"tool_name": "notify_payroll", "tool_input": {"employee_id": 2688360}},
                        {"tool_name": "check_contact_info", "tool_input": {"employee_id": 2688360}},
                        {"tool_name": "update_contact_info", "tool_input": {"employee_id": 2688360, "new_phone": 3051129988}},
                        {"tool_name": "complete_case", "tool_input": {"employee_id": 2688360}}
                    ],
                    "agent_sequence": "update_address"
                }
            },
            "complex_routines/py/sonnet/trajectory.json": [
                {
                    "customer_id": 5,
                    "trajectory": [
                        {"tool_name": "ask_for_basic_flight_details", "tool_input": {}},
                        {"tool_name": "get_customer_preferences", "tool_input": {"customer_id": 4847955}},
                        {"tool_name": "get_customer_frequent_traveler_status", "tool_input": {"customer_id": 4847955}},
                        {"tool_name": "search_regular_flights", "tool_input": {
                            "origin": "SFO", "destination": "CDG",
                            "departure_date": "2025-07-05", "return_date": "2025-08-03",
                            "cabin_preference": "Economy", "seat_preference": "Aisle"
                        }},
                        {"tool_name": "get_passport_visa_info", "tool_input": {"customer_id": 4847955}},
                        {"tool_name": "check_visa_requirements", "tool_input": {"customer_id": 4847955, "destination": "CDG"}},
                        {"tool_name": "get_customer_payment_method", "tool_input": {"customer_id": 4847955}},
                        {"tool_name": "create_booking_with_points", "tool_input": {"flight_number": 6115}},
                        {"tool_name": "complete_case", "tool_input": {"customer_id": 4847955}}
                    ],
                    "agent_sequence": "book_flight"
                }
            ],
            # Ignored files / bad or irrelevant
            "simple_routines/json/.ipynb_checkpoints/trajectory.json": [
                {"customer_id": 999, "trajectory": 999, "agent_sequence": "noop"}
            ],
            "intermediate_routines/json/package.json": "{}",
            "complex_routines/json/llama/not_trajectory.json": [
                {"customer_id": 6, "trajectory": 1.0, "agent_sequence": "book_flight"}
            ],
            "simple_routines/json/gpt4.1/bad.json": "{this is not valid JSON}"
        }

        for rel_path, content in structure.items():
            file_path = Path(self.tmp_dir) / rel_path
            file_path.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(content, (list, dict)):
                file_path.write_text(json.dumps(content))
            else:
                file_path.write_text(content)

    def tearDown(self):
        shutil.rmtree(self.tmp_dir)

    def test_load_returns_dataframe(self):
        df = tu.load_metric_wide(self.tmp_dir, 'trajectory', 'full')
        assert isinstance(df, pd.DataFrame)
        assert not df.empty
        assert "agent_sequence" in df.columns
        assert df["agent_sequence"].isin(["check_order_status", "update_address", "book_flight"]).all()
        assert len(df) == 6

    def test_column_names_include_model_name(self):
        df = tu.load_metric_wide(self.tmp_dir, 'trajectory', 'full')
        assert "json_llama" in df.columns

    def test_tool_name_in_json_llama_for_customer_3(self):
        df = tu.load_metric_wide(self.tmp_dir, 'trajectory', 'full')
        traj_cust_3 = df.loc[df["customer_id"] == 3, "json_llama"].values[0]
        assert any(step["tool_name"] == "get_employment_details" for step in traj_cust_3)

    def test_expected_trajectory_for_customer_3(self):
        df = tu.load_metric_wide(self.tmp_dir, 'trajectory', 'full')
        expected_trajectory = [
            {"tool_name": "get_employment_details", "tool_input": {"employee_id": 2688358}},
            {"tool_name": "validate_address", "tool_input": {"address": "654 Elm Dr, Denver, CO 80202"}},
            {"tool_name": "update_employee_address", "tool_input": {"employee_id": 2688358, "address": "654 Elm Dr, Denver, CO 80202"}},
            {"tool_name": "notify_payroll", "tool_input": {"employee_id": 2688358}},
            {"tool_name": "check_contact_info", "tool_input": {"employee_id": 2688358}},
            {"tool_name": "update_contact_info", "tool_input": {"employee_id": 2688358, "new_phone": 4092452857}},
            {"tool_name": "complete_case", "tool_input": {"employee_id": 2688358}}
        ]
        traj_cust_3 = df.loc[df["customer_id"] == 3, "json_llama"].values[0]
        assert traj_cust_3 == expected_trajectory

    def test_expected_trajectory_for_customer_5(self):
        df = tu.load_metric_wide(self.tmp_dir, 'trajectory', 'full')
        expected_trajectory_customer5 = [
            {"tool_name": "ask_for_basic_flight_details", "tool_input": {}},
            {"tool_name": "get_customer_preferences", "tool_input": {"customer_id": 4847955}},
            {"tool_name": "get_customer_frequent_traveler_status", "tool_input": {"customer_id": 4847955}},
            {"tool_name": "search_regular_flights", "tool_input": {
                "origin": "SFO", "destination": "CDG",
                "departure_date": "2025-07-05", "return_date": "2025-08-03",
                "cabin_preference": "Economy", "seat_preference": "Aisle"
            }},
            {"tool_name": "get_passport_visa_info", "tool_input": {"customer_id": 4847955}},
            {"tool_name": "check_visa_requirements", "tool_input": {"customer_id": 4847955, "destination": "CDG"}},
            {"tool_name": "get_customer_payment_method", "tool_input": {"customer_id": 4847955}},
            {"tool_name": "create_booking_with_points", "tool_input": {"flight_number": 6115}},
            {"tool_name": "complete_case", "tool_input": {"customer_id": 4847955}}
        ]
        traj_cust_5 = df.loc[df["customer_id"] == 5, "py_sonnet"].values[0]
        assert traj_cust_5 == expected_trajectory_customer5


class TestParseToolCallLines(unittest.TestCase):

    def test_basic_parsing(self):
        text = "tool_name(a=1, b='test') -> [some output]"
        result = tu._parse_tool_call_lines(text)
        parsed = ast.literal_eval(result)
        expected = [{"tool_name": "tool_name", "tool_input": {"a": 1, "b": "test"}}]
        self.assertEqual(parsed, expected)

    def test_multiple_lines(self):
        text = """tool_one(x=123)
tool_two(foo='bar', baz=[1,2,3]) -> result
"""
        result = tu._parse_tool_call_lines(text)
        parsed = ast.literal_eval(result)
        expected = [
            {"tool_name": "tool_one", "tool_input": {"x": 123}},
            {"tool_name": "tool_two", "tool_input": {"foo": "bar", "baz": [1, 2, 3]}}
        ]
        self.assertEqual(parsed, expected)

    def test_skips_sequence_lines(self):
        text = "sequence()"
        result = tu._parse_tool_call_lines(text)
        self.assertEqual(ast.literal_eval(result), [])

    def test_ignores_malformed_lines(self):
        text = "toolname just some garbage text"
        result = tu._parse_tool_call_lines(text)
        self.assertIsNone(result)

    def test_handles_non_literal_values(self):
        text = 'tool_name(a="hello", b=world)'  # `world` is not valid literal
        result = tu._parse_tool_call_lines(text)
        parsed = ast.literal_eval(result)
        expected = [{"tool_name": "tool_name", "tool_input": {"a": "hello", "b": "world"}}]
        self.assertEqual(parsed, expected)

    def test_ignores_empty_lines(self):
        text = """
        
tool(a=42)

        
"""
        result = tu._parse_tool_call_lines(text)
        parsed = ast.literal_eval(result)
        expected = [{"tool_name": "tool", "tool_input": {"a": 42}}]
        self.assertEqual(parsed, expected)


    def test_handles_prefixed_lines(self):
        text = "thought: I'm thinking... observation: curious. my final answer is: tool_name(a=10, b='x')"
        result = tu._parse_tool_call_lines(text)
        parsed = ast.literal_eval(result)
        expected = [{"tool_name": "tool_name", "tool_input": {"a": 10, "b": "x"}}]
        self.assertEqual(parsed, expected)


class TestCleanJsonList(unittest.TestCase):

    def assertCorrectionUsed(self, stats: Dict[str, int], key: str):
        self.assertIn(key, stats)
        self.assertEqual(stats[key], 1)

    def test_valid_trajectory_list(self):
        raw = [
            {
                "tool_name": "return_order_status",
                "tool_input": {"order_status": "Shipped"}
            },
            {
                "tool_name": "close_case",
                "tool_input": {"order_id": 48382}
            }
        ]
        cleaned, stats = tu.clean_json_list(raw)
        self.assertEqual(cleaned, raw)
        self.assertTrue(all(v == 0 for v in stats.values()))

    def test_json_string_valid(self):
        raw = '[{"tool_name": "x", "tool_input": {"key": "val"}}]'
        cleaned, stats = tu.clean_json_list(raw)
        self.assertEqual(cleaned[0]['tool_name'], "x")
        self.assertEqual(stats["initial_parse_fail"], 0)

    def test_markdown_fences(self):
        raw = "```json\n[{\"tool_name\": \"x\", \"tool_input\": {}}]\n```"
        cleaned, stats = tu.clean_json_list(raw)
        self.assertCorrectionUsed(stats, "markdown_fences")
        self.assertIsInstance(cleaned, list)

    def test_single_to_double_quotes(self):
        raw = "[{'tool_name': 'x', 'tool_input': {'order_id': 5}}]"
        cleaned, stats = tu.clean_json_list(raw)
        self.assertCorrectionUsed(stats, "single_not_double_quotes")
        self.assertEqual(cleaned[0]['tool_input']['order_id'], 5)

    def test_missing_commas(self):
        raw = '[{"a": 1}{"b": 2}]'
        cleaned, stats = tu.clean_json_list(raw)
        self.assertCorrectionUsed(stats, "missing_commas")
        self.assertEqual(len(cleaned), 2)

    def test_invalid_commas(self):
        raw = '[{"a": 1,}]'
        cleaned, stats = tu.clean_json_list(raw)
        self.assertCorrectionUsed(stats, "invalid_commas")
        self.assertEqual(cleaned[0]["a"], 1)

    def test_null_literal(self):
        raw = """ [\n  {\n {\"tool_name\": \"return_product_availability\", \"tool_input\": {\"product_id\": \"SKU-1005\", \"availability\": \"2\"}},\n      \"observation\": null\n  },\n  {\n      \"thought\": \"Finally, we close the case for the given customer_id.\",\n      \"action\": {\"tool_name\": \"close_case\", \"tool_input\": {\"customer_id\": 78790852}},\n      \"observation\": null\n  }\n]"""

        cleaned, stats = tu.clean_json_list(raw)
        self.assertCorrectionUsed(stats, "null_literals")

    def test_unbalanced_brackets(self):
        raw = '[{"a": 1}, {"b": 2}'
        cleaned, stats = tu.clean_json_list(raw)
        self.assertCorrectionUsed(stats, "bracket_mismatch")
        self.assertEqual(len(cleaned), 2)

    def test_placeholder_expr(self):
        raw = '[{"slot": "placeholder[user_input]}]'
        cleaned, stats = tu.clean_json_list(raw)
        self.assertCorrectionUsed(stats, "wrapped_placeholder_expr")
        self.assertEqual(cleaned[0]['slot'], 'placeholder[user_input]')
    
    def test_ellipses(self):
        raw = '[{...}{"tool_name": "x", "tool_input": {"text": "Loading"}}]'
        cleaned, stats = tu.clean_json_list(raw)
        self.assertCorrectionUsed(stats, "word_ellipses")

    def test_mismatched_quotes_numeric(self):
        raw = '[{"value": 123"}]'
        cleaned, stats = tu.clean_json_list(raw)
        self.assertCorrectionUsed(stats, "mismatched_quotes")
        self.assertEqual(cleaned[0]['value'], 123)

    def test_empty_string(self):
        cleaned, stats = tu.clean_json_list("")
        self.assertEqual(cleaned, [])
        self.assertTrue(all(v == 0 for v in stats.values()))

    def test_not_recovered(self):
        raw = "{bad json"
        cleaned, stats = tu.clean_json_list(raw)
        self.assertCorrectionUsed(stats, "initial_parse_fail")
        self.assertEqual(stats["unrecovered_traj"], 1 if "unrecovered_traj" in stats else 0)
        self.assertIsInstance(cleaned, list)

    def test_dict_instead_of_list(self):
        raw = '{"tool_name": "x", "tool_input": {"k": 1}}'
        cleaned, stats = tu.clean_json_list(raw)
        self.assertEqual(len(cleaned), 1)
        self.assertIsInstance(cleaned[0], dict)


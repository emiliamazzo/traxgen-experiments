import unittest
from io import StringIO
from unittest.mock import patch

from eval import *

class TestNormalizeStringTrajectories(unittest.TestCase):

    def test_single_trajectory(self):
        trajectory = [
            {'tool_name': 'ask_for_order_id', 'tool_input': {}},
            {'tool_name': 'get_order_status', 'tool_input': {'order_id': 93802}},
            {'tool_name': 'return_order_status', 'tool_input': {'order_status': 'Shipped'}},
            {'tool_name': 'close_case', 'tool_input': {'order_id': 93802}},
        ]
        expected = [
            {'tool_name': 'ask_for_order_id', 'tool_input': {}},
            {'tool_name': 'get_order_status', 'tool_input': {'order_id': '93802'}},
            {'tool_name': 'return_order_status', 'tool_input': {'order_status': 'shipped'}},
            {'tool_name': 'close_case', 'tool_input': {'order_id': '93802'}},
        ]
        self.assertEqual(normalize_string(trajectory), expected)

    def test_multiple_trajectories(self):
        trajectories = [
            [
                {'tool_name': 'ask_for_order_id', 'tool_input': {}},
                {'tool_name': 'get_order_status', 'tool_input': {'order_id': 10001}},
                {'tool_name': 'return_order_status', 'tool_input': {'order_status': 'Delivered'}},
                {'tool_name': 'close_case', 'tool_input': {'order_id': 10001}},
            ],
            [
                {'tool_name': 'ask_for_customer_name', 'tool_input': {}},
                {'tool_name': 'verify_customer', 'tool_input': {'name': ' Alice '}},
                {'tool_name': 'close_case', 'tool_input': {}},
            ]
        ]
        expected = [
            [
                {'tool_name': 'ask_for_order_id', 'tool_input': {}},
                {'tool_name': 'get_order_status', 'tool_input': {'order_id': '10001'}},
                {'tool_name': 'return_order_status', 'tool_input': {'order_status': 'delivered'}},
                {'tool_name': 'close_case', 'tool_input': {'order_id': '10001'}},
            ],
            [
                {'tool_name': 'ask_for_customer_name', 'tool_input': {}},
                {'tool_name': 'verify_customer', 'tool_input': {'name': 'alice'}},
                {'tool_name': 'close_case', 'tool_input': {}},
            ]
        ]
        self.assertEqual(normalize_string(trajectories), expected)

    def test_trajectory_with_mixed_types(self):
        trajectory = [
            {'tool_name': 'get_product_info', 'tool_input': {'product_id': 12345, 'details': None}},
            {'tool_name': 'return_product_info', 'tool_input': {'availability': ' In Stock '}},
        ]
        expected = [
            {'tool_name': 'get_product_info', 'tool_input': {'product_id': '12345', 'details': None}},
            {'tool_name': 'return_product_info', 'tool_input': {'availability': 'in stock'}},
        ]
        self.assertEqual(normalize_string(trajectory), expected)

    def test_trajectory_with_nested_lists(self):
        trajectory = [
            {
                'tool_name': 'batch_process',
                'tool_input': {
                    'items': [
                        {'item_id': 1, 'status': 'Pending'},
                        {'item_id': 2, 'status': 'Completed'}
                    ]
                }
            }
        ]
        expected = [
            {
                'tool_name': 'batch_process',
                'tool_input': {
                    'items': [
                        {'item_id': '1', 'status': 'pending'},
                        {'item_id': '2', 'status': 'completed'}
                    ]
                }
            }
        ]
        self.assertEqual(normalize_string(trajectory), expected)


class TestEnsureTrajList(unittest.TestCase):

    def test_single_dict(self):
        input_data = {'state': 1}
        expected = [[{'state': 1}]]
        self.assertEqual(ensure_traj_list(input_data), expected)

    def test_empty_list(self):
        input_data = []
        expected = []
        self.assertEqual(ensure_traj_list(input_data), expected)

    def test_list_of_lists_of_dicts(self):
        input_data = [[{'a': 1}], [{'b': 2}]]
        expected = [[{'a': 1}], [{'b': 2}]]
        self.assertEqual(ensure_traj_list(input_data), expected)

    def test_list_of_dicts(self):
        input_data = [{'a': 1}, {'b': 2}]
        expected = [[{'a': 1}, {'b': 2}]]
        self.assertEqual(ensure_traj_list(input_data), expected)

    def test_mixed_list(self):
        input_data = [{'a': 1}, "invalid", {'b': 2}]
        expected = [[{'a': 1}, "invalid", {'b': 2}]]
        self.assertEqual(ensure_traj_list(input_data), expected)

    def test_invalid_input_type(self):
        with self.assertRaises(ValueError):
            ensure_traj_list("invalid")

    def test_list_of_empty_lists(self):
        input_data = [[], []]
        expected = [[[], []]]
        self.assertEqual(ensure_traj_list(input_data), expected)

class TestIsStepList(unittest.TestCase):

    def test_list_of_dicts(self):
        self.assertTrue(is_step_list([{'a': 1}, {'b': 2}]))

    def test_list_of_lists_of_dicts(self):
        self.assertTrue(is_step_list([[{'a': 1}], [{'b': 2}]]))

    def test_non_list_input(self):
        self.assertFalse(is_step_list("not a list"))
        self.assertFalse(is_step_list({'a': 1}))
        self.assertFalse(is_step_list(None))
        self.assertFalse(is_step_list(123))

    def test_list_with_non_dicts(self):
        self.assertFalse(is_step_list([{'a': 1}, "invalid", {'b': 2}]))
        self.assertFalse(is_step_list([[{'a': 1}], ['not a dict']]))
        self.assertFalse(is_step_list([[{'a': 1}], [123]]))

    def test_list_of_empty_lists(self):
        self.assertFalse(is_step_list([[], []]))

    def test_empty_list(self):
        self.assertFalse(is_step_list([]))

    def test_list_of_lists_with_empty_list(self):
        self.assertFalse(is_step_list([[{'a': 1}], []]))

    def test_single_dict_in_list(self):
        self.assertTrue(is_step_list([{'a': 1}]))

    def test_single_list_of_dicts_in_list(self):
        self.assertTrue(is_step_list([[{'a': 1}, {'b': 2}]]))

    def test_nested_structure_with_extra_depth(self):
        self.assertFalse(is_step_list([[[{'a': 1}]]]))  # too deeply nested


class TestFlattenSteps(unittest.TestCase):

    def test_single_flat_step(self):
        trajs = [[{"tool_name": "search", "tool_input": {"query": "python"}}]]
        tools, steps = flatten_steps(trajs)
        self.assertEqual(tools, ["search"])
        self.assertEqual(steps, [("search", (("query", freeze_value("python")),))])

    def test_multiple_trajectories(self):
        trajs = [
            [{"tool_name": "tool1", "tool_input": {"a": 1}}],
            [{"tool_name": "tool2", "tool_input": {"b": 2}}]
        ]
        tools, steps = flatten_steps(trajs)
        self.assertEqual(tools, ["tool1", "tool2"])
        self.assertEqual(steps, [
            ("tool1", (("a", freeze_value(1)),)),
            ("tool2", (("b", freeze_value(2)),))
        ])

    def test_legacy_format(self):
        trajs = [[{"lookup": {"id": 5}}]]
        tools, steps = flatten_steps(trajs)
        self.assertEqual(tools, ["lookup"])
        self.assertEqual(steps, [("lookup", (("id", freeze_value(5)),))])

    def test_tool_input_none(self):
        trajs = [[{"tool_name": "hello", "tool_input": None}]]
        tools, steps = flatten_steps(trajs)
        self.assertEqual(tools, ["hello"])
        self.assertEqual(steps, [("hello", ())])

    def test_empty_dict(self):
        trajs = [[{}]]
        tools, steps = flatten_steps(trajs)
        self.assertEqual(tools, ["INVALID"])
        self.assertEqual(steps, [("INVALID", ())])

    def test_non_dict_non_list_step(self):
        trajs = [[123]]
        tools, steps = flatten_steps(trajs)
        self.assertEqual(tools, ["INVALID"])
        self.assertEqual(steps, [("INVALID", ())])

    def test_invalid_inner_list(self):
        trajs = [[["oops"]]]
        tools, steps = flatten_steps(trajs)
        self.assertEqual(tools, ["INVALID"])
        self.assertEqual(steps, [("INVALID", ())])

    def test_invalid_input_not_list_or_dict(self):
        trajs = "bad input"
        tools, steps = flatten_steps(trajs)
        self.assertEqual(tools, ["INVALID"])
        self.assertEqual(steps, [("INVALID", ())])

    def test_empty_input(self):
        trajs = []
        tools, steps = flatten_steps(trajs)
        self.assertEqual(tools, [])
        self.assertEqual(steps, [])


class TestFreezeValue(unittest.TestCase):
    def test_empty_tool_input(self):
        tool_input = {}
        expected = ()
        self.assertEqual(freeze_value(tool_input), expected)

    def test_simple_tool_input(self):
        tool_input = {'order_id': 82307}
        expected = (('order_id', 82307),)
        self.assertEqual(freeze_value(tool_input), expected)

    def test_string_value(self):
        tool_input = {'order_status': 'Delivered'}
        expected = (('order_status', 'Delivered'),)
        self.assertEqual(freeze_value(tool_input), expected)

    def test_nested_tool_input(self):
        tool_input = {
            'order_details': {
                'id': 82307,
                'items': ['shirt', 'pants']
            }
        }
        expected = (
            ('order_details', (
                ('id', 82307),
                ('items', ('shirt', 'pants'))
            )),
        )
        self.assertEqual(freeze_value(tool_input), expected)

    def test_list_of_tool_inputs(self):
        tool_input = [{'order_id': 82307}, {'order_status': 'Delivered'}]
        expected = (
            (('order_id', 82307),),
            (('order_status', 'Delivered'),)
        )
        self.assertEqual(freeze_value(tool_input), expected)

    def test_mixed_nested_structure(self):
        tool_input = {
            'user': 'Alice',
            'actions': [
                {'action': 'ask', 'params': {}},
                {'action': 'get_status', 'params': {'order_id': 82307}}
            ]
        }
        expected = (
            ('user', 'Alice'),
            ('actions', (
                (('action', 'ask'), ('params', ())),
                (('action', 'get_status'), ('params', (('order_id', 82307),)))
            ))
        )
        self.assertEqual(freeze_value(tool_input), expected)

    def test_primitive_values(self):
        self.assertEqual(freeze_value(42), 42)
        self.assertEqual(freeze_value("test"), "test")
        self.assertEqual(freeze_value(None), None)

class TestMakeTrajectorySet(unittest.TestCase):
    
    def test_single_trajectory(self):
        traj = [{'tool_name': 'ask_suspension_type', 'tool_input': {}}]
        result = make_trajectory_set(traj)
        expected = {
            (('ask_suspension_type', ()),)
        }
        self.assertEqual(result, expected)

    def test_multi_trajectory_variations(self):
        trajs = [
            [{'tool_name': 'ask_suspension_type', 'tool_input': {}},
             {'tool_name': 'ask_suspension_reason', 'tool_input': {}},
             {'tool_name': 'get_user_status', 'tool_input': {'employee_id': 5935138}},
             {'tool_name': 'suspend_account', 'tool_input': {'employee_id': 5935138, 'type': 'permanent', 'reason': 'Policy Violation'}},
             {'tool_name': 'send_suspension_confirmation', 'tool_input': {'employee_id': 5935138}},
             {'tool_name': 'close_case', 'tool_input': {'suspension_id': 727796}}],
            [{'tool_name': 'ask_suspension_reason', 'tool_input': {}},
             {'tool_name': 'ask_suspension_type', 'tool_input': {}},
             {'tool_name': 'get_user_status', 'tool_input': {'employee_id': 5935138}},
             {'tool_name': 'suspend_account', 'tool_input': {'employee_id': 5935138, 'type': 'permanent', 'reason': 'Policy Violation'}},
             {'tool_name': 'send_suspension_confirmation', 'tool_input': {'employee_id': 5935138}},
             {'tool_name': 'close_case', 'tool_input': {'suspension_id': 727796}}],
        ]

        result = make_trajectory_set(trajs)
        self.assertEqual(len(result), 2)

    def test_complex_multi_trajectory(self):
        trajs = [
            [{'tool_name': 'get_customer_loyalty_info', 'tool_input': {'customer_id': 8291541}},
             {'tool_name': 'get_booking_details', 'tool_input': {'customer_id': 8291541}},
             {'tool_name': 'check_cancellation_policy', 'tool_input': {'booking_id': 57969251}},
             {'tool_name': 'calculate_cancellation_fee', 'tool_input': {'booking_id': 57969251}},
             {'tool_name': 'offer_alternate_flight_options', 'tool_input': {'customer_id': 8291541, 'original_booking_id': 57969251}},
             {'tool_name': 'cancel_flight', 'tool_input': {'booking_id': 57969251}},
             {'tool_name': 'get_customer_payment_method', 'tool_input': {'customer_id': 8291541, 'booking_id': 57969251}},
             {'tool_name': 'process_refund', 'tool_input': {'booking_id': 57969251, 'payment_method': 'Points'}},
             {'tool_name': 'complete_case', 'tool_input': {'customer_id': 8291541}}],
            [{'tool_name': 'get_customer_loyalty_info', 'tool_input': {'customer_id': 8291541}},
             {'tool_name': 'get_booking_details', 'tool_input': {'customer_id': 8291541}},
             {'tool_name': 'calculate_cancellation_fee', 'tool_input': {'booking_id': 57969251}},
             {'tool_name': 'check_cancellation_policy', 'tool_input': {'booking_id': 57969251}},
             {'tool_name': 'offer_alternate_flight_options', 'tool_input': {'customer_id': 8291541, 'original_booking_id': 57969251}},
             {'tool_name': 'cancel_flight', 'tool_input': {'booking_id': 57969251}},
             {'tool_name': 'get_customer_payment_method', 'tool_input': {'customer_id': 8291541, 'booking_id': 57969251}},
             {'tool_name': 'process_refund', 'tool_input': {'booking_id': 57969251, 'payment_method': 'Points'}},
             {'tool_name': 'complete_case', 'tool_input': {'customer_id': 8291541}}],
            [{'tool_name': 'get_booking_details', 'tool_input': {'customer_id': 8291541}},
             {'tool_name': 'get_customer_loyalty_info', 'tool_input': {'customer_id': 8291541}},
             {'tool_name': 'check_cancellation_policy', 'tool_input': {'booking_id': 57969251}},
             {'tool_name': 'calculate_cancellation_fee', 'tool_input': {'booking_id': 57969251}},
             {'tool_name': 'offer_alternate_flight_options', 'tool_input': {'customer_id': 8291541, 'original_booking_id': 57969251}},
             {'tool_name': 'cancel_flight', 'tool_input': {'booking_id': 57969251}},
             {'tool_name': 'get_customer_payment_method', 'tool_input': {'customer_id': 8291541, 'booking_id': 57969251}},
             {'tool_name': 'process_refund', 'tool_input': {'booking_id': 57969251, 'payment_method': 'Points'}},
             {'tool_name': 'complete_case', 'tool_input': {'customer_id': 8291541}}],
            [{'tool_name': 'get_booking_details', 'tool_input': {'customer_id': 8291541}},
             {'tool_name': 'get_customer_loyalty_info', 'tool_input': {'customer_id': 8291541}},
             {'tool_name': 'calculate_cancellation_fee', 'tool_input': {'booking_id': 57969251}},
             {'tool_name': 'check_cancellation_policy', 'tool_input': {'booking_id': 57969251}},
             {'tool_name': 'offer_alternate_flight_options', 'tool_input': {'customer_id': 8291541, 'original_booking_id': 57969251}},
             {'tool_name': 'cancel_flight', 'tool_input': {'booking_id': 57969251}},
             {'tool_name': 'get_customer_payment_method', 'tool_input': {'customer_id': 8291541, 'booking_id': 57969251}},
             {'tool_name': 'process_refund', 'tool_input': {'booking_id': 57969251, 'payment_method': 'Points'}},
             {'tool_name': 'complete_case', 'tool_input': {'customer_id': 8291541}}],
        ]

        result = make_trajectory_set(trajs)
        self.assertTrue(len(result) > 1)

    def test_input_as_single_dict(self):
        traj = {'tool_name': 'close_case', 'tool_input': {'order_id': 82307}}
        result = make_trajectory_set(traj)
        expected = {
            (('close_case', (('order_id', 82307),)),)
        }
        self.assertEqual(result, expected)

    def test_input_as_list_of_dicts(self):
        traj = [
            {'tool_name': 'ask_for_order_id', 'tool_input': {}},
            {'tool_name': 'get_order_status', 'tool_input': {'order_id': 82307}},
            {'tool_name': 'return_order_status', 'tool_input': {'order_status': 'Delivered'}},
            {'tool_name': 'close_case', 'tool_input': {'order_id': 82307}},
        ]
        result = make_trajectory_set(traj)
        expected = {
            (
                ('ask_for_order_id', ()),
                ('get_order_status', (('order_id', 82307),)),
                ('return_order_status', (('order_status', 'Delivered'),)),
                ('close_case', (('order_id', 82307),)),
            )
        }
        self.assertEqual(result, expected)


class TestExactMatch(unittest.TestCase):
    def setUp(self):
        # Example multi-trajectories with same steps but different orders in outer list
        self.multi_trajs_1 = [
            [{'tool_name': 'get_customer_loyalty_info', 'tool_input': {'customer_id': 8291541}},
             {'tool_name': 'get_booking_details', 'tool_input': {'customer_id': 8291541}}],
            [{'tool_name': 'calculate_cancellation_fee', 'tool_input': {'booking_id': 57969251}},
             {'tool_name': 'check_cancellation_policy', 'tool_input': {'booking_id': 57969251}}]
        ]
        self.multi_trajs_2 = [
            [{'tool_name': 'calculate_cancellation_fee', 'tool_input': {'booking_id': 57969251}},
             {'tool_name': 'check_cancellation_policy', 'tool_input': {'booking_id': 57969251}}],
            [{'tool_name': 'get_customer_loyalty_info', 'tool_input': {'customer_id': 8291541}},
             {'tool_name': 'get_booking_details', 'tool_input': {'customer_id': 8291541}}]
        ]

        self.multi_trajs_3 = [
            [{'tool_name': 'calculate_cancellation_fee', 'tool_input': {'booking_id': 573969251}},
             {'tool_name': 'check_cancellation_policy', 'tool_input': {'booking_id': 57969251}}],
            [{'tool_name': 'get_customer_loyalty_info', 'tool_input': {'customer_id': 8291541}},
             {'tool_name': 'get_booking_details', 'tool_input': {'customer_id': 8291541}}]
        ]
        # Single trajectory example
        self.single_traj_1 = [{'tool_name': 'ask_suspension_type', 'tool_input': {'suspension_type': 'temporary'}},
                              {'tool_name': 'ask_suspension_reason', 'tool_input': {'reason': 'leave of absence'}}]
        self.single_traj_2 = [{'tool_name': 'ask_suspension_type', 'tool_input': {'suspension_type': 'temporary'}},
                              {'tool_name': 'ask_suspension_reason', 'tool_input': {'reason': 'leave of absence'}}]

        # Different trajectories example
        self.diff_trajs_1 = [
            [{'tool_name': 'get_customer_loyalty_info', 'tool_input': {'customer_id': 8291541}}]
        ]
        self.diff_trajs_2 = [
            [{'tool_name': 'get_booking_details', 'tool_input': {'customer_id': 8291541}}]
        ]

    def test_same_multitrajectories_different_order(self):
        # The same sets of trajectories but in different order should be equal
        self.assertTrue(exact_match(self.multi_trajs_1, self.multi_trajs_2))

    def test_same_single_trajectory(self):
        # Same single trajectory lists should match exactly
        self.assertTrue(exact_match(self.single_traj_1, self.single_traj_2))

    def test_different_trajectories(self):
        # Different trajectories should not match
        self.assertFalse(exact_match(self.diff_trajs_1, self.diff_trajs_2))

    def test_single_vs_list_wrapped(self):
        # Single trajectory passed as dict/list vs wrapped in list
        traj = [{'tool_name': 'ask_suspension_type', 'tool_input': {'suspension_type': 'temporary'}}]
        self.assertTrue(exact_match(traj, [traj]))
        
    def test_one_small_param_diff(self):
        # Different trajectories should not match
        self.assertFalse(exact_match(self.multi_trajs_2, self.multi_trajs_3))

class TestCountElements(unittest.TestCase):
    def test_list_of_trajectories(self):
        trajs = [
            [{'tool_name': 'ask_suspension_type', 'tool_input': {}}, {'tool_name': 'ask_suspension_reason', 'tool_input': {}}, {'tool_name': 'get_user_status', 'tool_input': {'employee_id': 2663423}}, {'tool_name': 'ask_reactivation_date', 'tool_input': {}}, {'tool_name': 'suspend_account', 'tool_input': {'employee_id': 2663423, 'type': 'temporary', 'reason': 'Leave of Absence', 'reactivation_date': '2025-06-11'}}, {'tool_name': 'send_suspension_confirmation', 'tool_input': {'employee_id': 2663423}}, {'tool_name': 'close_case', 'tool_input': {'suspension_id': 908962}}],
            [{'tool_name': 'ask_suspension_reason', 'tool_input': {}}, {'tool_name': 'ask_suspension_type', 'tool_input': {}}, {'tool_name': 'get_user_status', 'tool_input': {'employee_id': 2663423}}, {'tool_name': 'ask_reactivation_date', 'tool_input': {}}, {'tool_name': 'suspend_account', 'tool_input': {'employee_id': 2663423, 'type': 'temporary', 'reason': 'Leave of Absence', 'reactivation_date': '2025-06-11'}}, {'tool_name': 'send_suspension_confirmation', 'tool_input': {'employee_id': 2663423}}, {'tool_name': 'close_case', 'tool_input': {'suspension_id': 908962}}]
        ]
        self.assertEqual(count_elements(trajs), 2)

    def test_single_trajectory(self):
        traj = [{'tool_name': 'ask_for_basic_flight_details', 'tool_input': {'origin': 'LAX', 'destination': 'CDG', 'departure_date': '2025-06-27', 'return_date': '2025-08-05'}}, {'tool_name': 'get_customer_preference', 'tool_input': {'customer_id': 4563981, 'cabin_preference': 'Business', 'seat_preference': 'Window'}}, {'tool_name': 'get_customer_frequent_traveler_status', 'tool_input': {'customer_id': 4563981}}, {'tool_name': 'search_priority_flight', 'tool_input': {'origin': 'LAX', 'destination': 'CDG', 'departure_date': '2025-06-27', 'return_date': '2025-08-05', 'cabin_preference': 'Business', 'seat_preference': 'Window'}}, {'tool_name': 'check_visa_requirement', 'tool_input': {'customer_id': 4563981, 'destination': 'CDG'}}, {'tool_name': 'get_customer_payment_method', 'tool_input': {'customer_id': 4563981}}, {'tool_name': 'create_booking', 'tool_input': {'flight_number': 6096}}, {'tool_name': 'add_special_service', 'tool_input': {'booking_id': 49154716, 'service_type': 'Visual Assistance'}}, {'tool_name': 'notify_airport_ground_team', 'tool_input': {'customer_id': 4563981, 'booking_id': 49154716, 'service_type': 'Visual Assistance'}}, {'tool_name': 'complete_case', 'tool_input': {'customer_id': 4563981}}]
        self.assertEqual(count_elements(traj), 1)

    def test_nested_list_single_trajectory(self):
        nested_traj = [[{'tool_name': 'ask_for_order_id', 'tool_input': {}}, {'tool_name': 'get_order_status', 'tool_input': {'order_id': 19698}}, {'tool_name': 'return_order_status', 'tool_input': {'order_status': 'Delivered'}}, {'tool_name': 'close_case', 'tool_input': {'order_id': 19698}}]]
        self.assertEqual(count_elements(nested_traj), 1)

    def test_empty_list(self):
        self.assertEqual(count_elements([]), 0)  # empty list treated as single list


class TestTrajectoryCountAgreement(unittest.TestCase):
    def test_both_empty(self):
        gt = []
        pred = []
        gt_count, pred_count, perc = trajectory_count_agreement(pred, gt)
        self.assertEqual(gt_count, 0)
        self.assertEqual(pred_count, 0)
        self.assertEqual(perc, 0)  # Both empty => 0%

    def test_perfect_match(self):
        gt = [[1], [2], [3]]
        pred = [[4], [5], [6]]
        gt_count, pred_count, perc = trajectory_count_agreement(pred, gt)
        self.assertEqual(gt_count, 3)
        self.assertEqual(pred_count, 3)
        self.assertEqual(perc, 100)  # Perfect match

    def test_under_prediction(self):
        gt = [[1], [2], [3], [4]]
        pred = [[5], [6]]
        gt_count, pred_count, perc = trajectory_count_agreement(pred, gt)
        self.assertEqual(gt_count, 4)
        self.assertEqual(pred_count, 2)
        self.assertEqual(perc, 50)  # Predicted half of GT

    def test_over_prediction(self):
        gt = [[1], [2]]
        pred = [[3], [4], [5], [6]]
        gt_count, pred_count, perc = trajectory_count_agreement(pred, gt)
        self.assertEqual(gt_count, 2)
        self.assertEqual(pred_count, 4)
        self.assertEqual(perc, 200)  # Predicted twice GT count

    def test_single_list_gt(self):
        gt = [1, 2, 3]
        pred = [[4], [5], [6]]
        gt_count, pred_count, perc = trajectory_count_agreement(pred, gt)
        self.assertEqual(gt_count, 1)  # Single list counts as 1
        self.assertEqual(pred_count, 3)
        self.assertEqual(perc, 300)  # 3/1 * 100 = 300

    def test_single_list_pred(self):
        gt = [[1], [2], [3]]
        pred = [4, 5, 6]
        gt_count, pred_count, perc = trajectory_count_agreement(pred, gt)
        self.assertEqual(gt_count, 3)
        self.assertEqual(pred_count, 1)
        self.assertEqual(perc, 33.33333333333333)  # 1/3 * 100


class TestSafeLiteralEval(unittest.TestCase):
    def test_non_string_input(self):
        self.assertEqual(safe_literal_eval(123), 123)
        self.assertEqual(safe_literal_eval([1, 2, 3]), [1, 2, 3])
        self.assertEqual(safe_literal_eval({'a': 1}), {'a': 1})

    def test_valid_json_string(self):
        self.assertEqual(safe_literal_eval('{"key": "value"}'), {"key": "value"})
        self.assertEqual(safe_literal_eval('[1, 2, 3]'), [1, 2, 3])
        self.assertEqual(safe_literal_eval('true'), True)  # JSON true → Python True
        self.assertEqual(safe_literal_eval('null'), None)  # JSON null → Python None

    def test_invalid_json_but_valid_python_literal(self):
        # JSON fails because single quotes not valid JSON
        self.assertEqual(safe_literal_eval("{'a': 1}"), {'a': 1})
        self.assertEqual(safe_literal_eval("(1, 2)"), (1, 2))
        self.assertEqual(safe_literal_eval("{1, 2, 3}"), {1, 2, 3})

    def test_invalid_json_and_invalid_python_literal(self):
        # Neither JSON nor ast.literal_eval will parse these
        self.assertEqual(safe_literal_eval("not a json or literal"), "not a json or literal")
        self.assertEqual(safe_literal_eval("123abc"), "123abc")

    def test_empty_string(self):
        self.assertEqual(safe_literal_eval(''), '')

class TestLoadAndParseDF(unittest.TestCase):
    def setUp(self):
        self.csv_data = """id,traj1,traj2
            1,"[1, 2, 3]","{'a': 1}"
            2,"[4, 5, 6]","{'b': 2}"
            3,"[]","{}"
            """
        # Columns we want to parse as Python objects
        self.traj_cols = ['traj1', 'traj2']

    def test_load_and_parse(self):
        fake_file = StringIO(self.csv_data)
        
        # patch pd.read_csv to read from StringIO
        df = load_and_parse_df(fake_file, self.traj_cols)
        
        self.assertIsInstance(df.loc[0, 'traj1'], list)
        self.assertEqual(df.loc[0, 'traj1'], [1, 2, 3])
        
        self.assertIsInstance(df.loc[0, 'traj2'], dict)
        self.assertEqual(df.loc[0, 'traj2'], {'a': 1})
        
        self.assertEqual(df.loc[2, 'traj1'], [])
        self.assertEqual(df.loc[2, 'traj2'], {})

class TestComputeGroupedMetrics(unittest.TestCase):

    def setUp(self):
        data = {
            'routine': ['A', 'A', 'B', 'B'],
            'pred1_Exact-Match (%)': [1, 0, 1, 1],
            'pred1_Count (%)': [50, 60, 70, 80],
            'pred1_Tool F1': [0.5, 0.6, 0.7, 0.8],
            'pred1_Param F1': [0.4, 0.5, 0.6, 0.7],
            'pred1_LCS % tools': [0.3, 0.4, 0.5, 0.6],
            'pred1_LCS % params': [0.2, 0.3, 0.4, 0.5],
            'pred1_Prefix % tools': [0.1, 0.2, 0.3, 0.4],
            'pred1_Prefix % params': [0.0, 0.1, 0.2, 0.3],

            'pred2_Exact-Match (%)': [0, 1, 1, 0],
            'pred2_Count (%)': [55, 65, 75, 85],
            'pred2_Tool F1': [0.55, 0.65, 0.75, 0.85],
            'pred2_Param F1': [0.45, 0.55, 0.65, 0.75],
            'pred2_LCS % tools': [0.35, 0.45, 0.55, 0.65],
            'pred2_LCS % params': [0.25, 0.35, 0.45, 0.55],
            'pred2_Prefix % tools': [0.15, 0.25, 0.35, 0.45],
            'pred2_Prefix % params': [0.05, 0.15, 0.25, 0.35],
        }
        self.df = pd.DataFrame(data)
        self.pred_cols = ['pred1', 'pred2']
        self.metrics = ["Exact-Match (%)", "Count (%)", "Tool F1", "Param F1",
                        "LCS % tools", "LCS % params", "Prefix % tools", "Prefix % params"]

    def test_output_shape_and_columns(self):
        grouped = compute_grouped_metrics(self.df, self.pred_cols, self.metrics)
        
        # Should group by 2 routines: A, B
        self.assertEqual(len(grouped), 2)
        
        # Check columns: routine + (pred_cols * metrics * 2)
        expected_cols = ['routine']
        for col in self.pred_cols:
            for metric in self.metrics:
                expected_cols.append(f"{col}_{metric}_mean")
                expected_cols.append(f"{col}_{metric}_std")
        self.assertListEqual(list(grouped.columns), expected_cols)

    def test_aggregation_values(self):
        grouped = compute_grouped_metrics(self.df, self.pred_cols, self.metrics)
        
        # Check for routine 'A'
        routine_a_rows = self.df[self.df['routine'] == 'A']
        expected_mean = routine_a_rows['pred1_Exact-Match (%)'].mean()
        expected_std = routine_a_rows['pred1_Exact-Match (%)'].std(ddof=1)  # pandas default is ddof=1
        
        actual_mean = grouped.loc[grouped['routine'] == 'A', 'pred1_Exact-Match (%)_mean'].values[0]
        actual_std = grouped.loc[grouped['routine'] == 'A', 'pred1_Exact-Match (%)_std'].values[0]
        
        self.assertAlmostEqual(expected_mean, actual_mean, places=7)
        self.assertAlmostEqual(expected_std, actual_std, places=3) 

        new_expected_mean = 0.5
        new_expected_std = 0.707

        self.assertAlmostEqual(new_expected_mean, actual_mean, places=7)
        self.assertAlmostEqual(new_expected_std, actual_std, places=3) 
      

        # Check for routine 'B'
        routine_b_rows = self.df[self.df['routine'] == 'B']
        expected_mean_b = routine_b_rows['pred2_Param F1'].mean()
        expected_std_b = routine_b_rows['pred2_Param F1'].std(ddof=1)
        
        actual_mean_b = grouped.loc[grouped['routine'] == 'B', 'pred2_Param F1_mean'].values[0]
        actual_std_b = grouped.loc[grouped['routine'] == 'B', 'pred2_Param F1_std'].values[0]
        
        self.assertAlmostEqual(expected_mean_b, actual_mean_b, places=7)
        self.assertAlmostEqual(expected_std_b, actual_std_b, places=3)

        new_expected_mean = 0.7
        new_expected_std = 0.0707

        self.assertAlmostEqual(new_expected_mean, actual_mean_b, places=7)
        self.assertAlmostEqual(new_expected_std, actual_std_b, places=3) 


class TestLcsSubstrLength:

    def test_empty_lists(self):
        assert contiguous_overlap_length([], []) == 0

    def test_one_empty(self):
        assert contiguous_overlap_length([1, 2, 3], []) == 0
        assert contiguous_overlap_length([], [1, 2, 3]) == 0

    def test_identical_lists(self):
        assert contiguous_overlap_length([1, 2, 3], [1, 2, 3]) == 3

    def test_no_common_substring(self):
        assert contiguous_overlap_length([1, 2, 3], [4, 5, 6]) == 0

    def test_partial_match(self):
        assert contiguous_overlap_length([1, 2, 3, 4], [2, 3]) == 2
        assert contiguous_overlap_length([0, 1, 2, 3, 4], [2, 3, 5]) == 2

    def test_substring_not_subsequence(self):
        assert contiguous_overlap_length([1, 2, 3, 4], [2, 4]) == 1  # Not contiguous

    def test_match_at_start(self):
        assert contiguous_overlap_length([1, 2, 3], [1, 2]) == 2

    def test_match_at_end(self):
        assert contiguous_overlap_length([1, 2, 3], [2, 3]) == 2

    def test_repeated_elements(self):
        assert contiguous_overlap_length([1, 2, 2, 3], [2, 2]) == 2
        assert contiguous_overlap_length([1, 2, 2, 3], [2, 3]) == 2

    def test_strings(self):
        assert contiguous_overlap_length(list("abcdef"), list("zcdemf")) == 3  # 'cde'

    def test_nested_lists(self):
        a = [[1], [2], [3]]
        b = [[2], [3]]
        assert contiguous_overlap_length(a, b) == 2
        
    def test_full_match_dict_sequence(self):
        gt = [
            {'tool_name': 'ask_for_order_id', 'tool_input': {}},
            {'tool_name': 'get_order_status', 'tool_input': {'order_id': 21780}},
            {'tool_name': 'return_order_status', 'tool_input': {'order_status': 'Delivered'}},
            {'tool_name': 'close_case', 'tool_input': {'order_id': 21780}},
        ]
        pred = [
            {'tool_name': 'ask_for_order_id', 'tool_input': {}},
            {'tool_name': 'get_order_status', 'tool_input': {'order_id': 21780}},
            {'tool_name': 'return_order_status', 'tool_input': {'order_status': 'Delivered'}},
            {'tool_name': 'close_case', 'tool_input': {'order_id': 21780}},
        ]
        assert contiguous_overlap_length(gt, pred) == 4

    def test_partial_match_with_extra_fields(self):
        gt = [
            {'tool_name': 'ask_for_order_id', 'tool_input': {}},
            {'tool_name': 'check_order_exists', 'tool_input': {'order_id': 83508}},
            {'tool_name': 'send_email_receipt', 'tool_input': {'order_id': 83508}},
            {'tool_name': 'complete_case', 'tool_input': {'customer_id': 33452442}},
        ]
        pred = [
            {'tool_name': 'ask_for_order_id', 'tool_input': {}},
            {'tool_name': 'check_order_exists', 'tool_input': {'order_id': 83508}},
            # payload differs: extra product_id
            {'tool_name': 'send_email_receipt', 'tool_input': {'order_id': 83508, 'product_id': 'SKU-1002'}},
            {'tool_name': 'complete_case', 'tool_input': {'customer_id': 33452442}},
        ]
        # only the first two match contiguously, then break, then one more match
        assert contiguous_overlap_length(gt, pred) == 2

    def test_no_predicted_actions(self):
        gt = [
            {'tool_name': 'ask_for_order_id', 'tool_input': {}},
            {'tool_name': 'get_order_status', 'tool_input': {'order_id': 13717}},
            {'tool_name': 'return_order_status', 'tool_input': {'order_status': 'Shipped'}},
            {'tool_name': 'close_case', 'tool_input': {'order_id': 13717}},
        ]
        pred = []
        assert contiguous_overlap_length(gt, pred) == 0

    def test_incorrect_output_format(self):
        gt = [
            {'tool_name': 'ask_for_basic_flight_details', 'tool_input': {}},
            {'tool_name': 'get_customer_preferences', 'tool_input': {'customer_id': 1802531}},
            {'tool_name': 'get_customer_frequent_traveler_status', 'tool_input': {'customer_id': 1802531}},
            {'tool_name': 'search_regular_flights', 'tool_input': {
                'origin': 'SEA', 'destination': 'EZE',
                'departure_date': '2025-06-17', 'return_date': '2025-08-07',
                'cabin_preference': 'Economy', 'seat_preference': 'Window'
            }},
            {'tool_name': 'get_passport_visa_info', 'tool_input': {'customer_id': 1802531}},
            {'tool_name': 'check_visa_requirements', 'tool_input': {'customer_id': 1802531, 'destination': 'EZE'}},
            {'tool_name': 'get_customer_payment_method', 'tool_input': {'customer_id': 1802531}},
            {'tool_name': 'create_booking_with_points', 'tool_input': {'flight_number': 9310}},
            {'tool_name': 'add_special_services', 'tool_input': {'booking_id': 52222483, 'service_type': 'Visual Assistance'}},
            {'tool_name': 'complete_case', 'tool_input': {'customer_id': 1802531}},
        ]
        pred = ['incorrect_output_format_returned']
        # no element-level match
        assert contiguous_overlap_length(gt, pred) == 0

class TestCalculateContiguousLcs:

    def test_empty_b(self):
        assert contiguous_overlap_score([1, 2, 3], []) == 0.0

    def test_empty_a(self):
        assert contiguous_overlap_score([], [1, 2, 3]) == 0.0

    def test_identical_lists(self):
        assert contiguous_overlap_score([1, 2, 3], [1, 2, 3]) == 100.0

    def test_partial_match(self):
        assert contiguous_overlap_score([1, 2, 3, 4], [2, 3]) == 50.
        assert contiguous_overlap_score([1, 2, 3], [2, 4]) == 33.33
        assert contiguous_overlap_score([0, 1, 2, 3], [1, 2, 3]) == 75.00

    def test_match_ratio(self):
        assert contiguous_overlap_score([1, 2, 3, 4], [3, 4, 5, 6]) == 50.0
        assert contiguous_overlap_score([1, 2, 3, 4], [4, 5, 6]) == 25.00

    def test_no_common(self):
        assert contiguous_overlap_score([1, 2, 3], [7, 8, 9]) == 0.0

    def test_rounded_results(self):
        result = contiguous_overlap_score([1, 2, 3, 4, 5], [3, 4, 5, 6])
        assert result == 60.00

    def test_nested_objects(self):
        assert contiguous_overlap_score([[1], [2], [3]], [[2], [3]]) == 66.67

    def test_strings(self):
        assert contiguous_overlap_score(list("abcdef"), list("zcdemf")) == 50.0

    def test_full_match_percentage(self):
        gt = [
            {'tool_name': 'ask_for_order_id', 'tool_input': {}},
            {'tool_name': 'get_order_status', 'tool_input': {'order_id': 21780}},
            {'tool_name': 'return_order_status', 'tool_input': {'order_status': 'Delivered'}},
            {'tool_name': 'close_case', 'tool_input': {'order_id': 21780}},
        ]
        pred = list(gt)  # identical
        assert contiguous_overlap_score(gt, pred) == 100.00

    def test_partial_match_percentage(self):
        gt = [
            {'tool_name': 'ask_for_order_id', 'tool_input': {}},
            {'tool_name': 'check_order_exists', 'tool_input': {'order_id': 83508}},
            {'tool_name': 'send_email_receipt', 'tool_input': {'order_id': 83508}},
            {'tool_name': 'complete_case', 'tool_input': {'customer_id': 33452442}},
        ]
        pred = [
            {'tool_name': 'ask_for_order_id', 'tool_input': {}},
            {'tool_name': 'check_order_exists', 'tool_input': {'order_id': 83508}},
            {'tool_name': 'send_email_receipt', 'tool_input': {'order_id': 83508, 'product_id': 'SKU-1002'}},
            {'tool_name': 'complete_case', 'tool_input': {'customer_id': 33452442}},
        ]
        # max contiguous match = 2 out of 4
        assert contiguous_overlap_score(gt, pred) == 50.00

    def test_empty_prediction_percentage(self):
        gt = [1, 2, 3]  # length doesn't matter here
        pred = []
        assert contiguous_overlap_score(gt, pred) == 0.00

    def test_incorrect_format_percentage(self):
        gt = list(range(10))
        pred = ['foo']
        # no match => 0%
        assert contiguous_overlap_score(gt, pred) == 0.00


class TestAggregateOverlapScore:

    def test_empty_lists(self):
        assert aggregate_overlap_score([], []) == 0.0

    def test_one_empty(self):
        assert aggregate_overlap_score([1, 2, 3], []) == 0.0
        assert aggregate_overlap_score([], [1, 2, 3]) == 0.0

    def test_identical_lists(self):
        assert aggregate_overlap_score([1, 2, 3], [1, 2, 3]) == 100.0

    def test_no_common_elements(self):
        assert aggregate_overlap_score([1, 2, 3], [4, 5, 6]) == 0.0

    def test_partial_match(self):
        assert aggregate_overlap_score([1, 2, 3, 4], [2, 3]) == 50.0
        assert aggregate_overlap_score([0, 1, 2, 3, 4], [2, 3, 5]) == 40.0

    def test_substring_not_subsequence(self):
        assert aggregate_overlap_score([1, 2, 3, 4], [2, 4]) == 50.0  # two separate matches: [2], [4]

    def test_match_at_start(self):
        assert aggregate_overlap_score([1, 2, 3], [1, 2]) == 66.67

    def test_match_at_end(self):
        assert aggregate_overlap_score([1, 2, 3], [2, 3]) == 66.67

    def test_repeated_elements(self):
        assert aggregate_overlap_score([1, 2, 2, 3], [2, 2]) == 50.0
        assert aggregate_overlap_score([1, 2, 2, 3], [2, 3]) == 50.0

    def test_strings(self):
        assert aggregate_overlap_score(list("abcdef"), list("zcdemf")) == 66.67  # 'cde' + 'f'

    def test_nested_lists(self):
        a = [(1,), (2,), (3,)]
        b = [(2,), (3,)]
        assert aggregate_overlap_score(a, b) == 66.67

    def test_full_match_dict_sequence(self):
        gt = [
            (('tool_name', 'ask_for_order_id'), ('tool_input', ())),
            (('tool_name', 'get_order_status'), ('tool_input', (('order_id', 21780),))),
            (('tool_name', 'return_order_status'), ('tool_input', (('order_status', 'Delivered'),))),
            (('tool_name', 'close_case'), ('tool_input', (('order_id', 21780),))),
        ]
        pred = gt.copy()
        assert aggregate_overlap_score(gt, pred) == 100.0

        
    def test_partial_match_with_extra_fields(self):
        gt = [
            (('tool_name', 'ask_for_order_id'), ('tool_input', ())),
            (('tool_name', 'check_order_exists'), ('tool_input', (('order_id', 83508),))),
            (('tool_name', 'send_email_receipt'), ('tool_input', (('order_id', 83508),))),
            (('tool_name', 'complete_case'), ('tool_input', (('customer_id', 33452442),))),
        ]
        pred = [
            (('tool_name', 'ask_for_order_id'), ('tool_input', ())),
            (('tool_name', 'check_order_exists'), ('tool_input', (('order_id', 83508),))),
            (('tool_name', 'send_email_receipt'), ('tool_input', (('order_id', 83508), ('product_id', 'SKU-1002')))),
            (('tool_name', 'complete_case'), ('tool_input', (('customer_id', 33452442),))),
        ]
        assert aggregate_overlap_score(gt, pred) == 75.0

    def test_no_predicted_actions(self):
        gt = [
            (('tool_name', 'ask_for_order_id'), ('tool_input', ())),
            (('tool_name', 'get_order_status'), ('tool_input', (('order_id', 13717),))),
            (('tool_name', 'return_order_status'), ('tool_input', (('order_status', 'Shipped'),))),
            (('tool_name', 'close_case'), ('tool_input', (('order_id', 13717),))),
        ]
        pred = []
        assert aggregate_overlap_score(gt, pred) == 0.0
        
    def test_incorrect_output_format(self):
        gt = [
            (('tool_name', 'ask_for_basic_flight_details'), ('tool_input', ())),
            (('tool_name', 'get_customer_preferences'), ('tool_input', (('customer_id', 1802531),))),
            (('tool_name', 'get_customer_frequent_traveler_status'), ('tool_input', (('customer_id', 1802531),))),
            (('tool_name', 'search_regular_flights'), ('tool_input', (
                ('origin', 'SEA'), ('destination', 'EZE'),
                ('departure_date', '2025-06-17'), ('return_date', '2025-08-07'),
                ('cabin_preference', 'Economy'), ('seat_preference', 'Window'),
            ))),
            (('tool_name', 'get_passport_visa_info'), ('tool_input', (('customer_id', 1802531),))),
            (('tool_name', 'check_visa_requirements'), ('tool_input', (('customer_id', 1802531), ('destination', 'EZE')))),
            (('tool_name', 'get_customer_payment_method'), ('tool_input', (('customer_id', 1802531),))),
            (('tool_name', 'create_booking_with_points'), ('tool_input', (('flight_number', 9310),))),
            (('tool_name', 'add_special_services'), ('tool_input', (('booking_id', 52222483), ('service_type', 'Visual Assistance')))),
            (('tool_name', 'complete_case'), ('tool_input', (('customer_id', 1802531),))),
        ]
        pred = [('incorrect_output_format_returned',)]
        assert aggregate_overlap_score(gt, pred) == 0.0


    def test_disjoint_matching_blocks(self):
        gt = [1, 2, 3, 4, 5]
        pred = [1, 9, 2, 10, 3, 11, 4, 12, 5]
        # LCS = 1 (no contiguous subsequence)
        assert contiguous_overlap_length(gt, pred) == 1
        # Aggregate overlap: matches 1,2,3,4,5 = 5/5 = 100%
        assert aggregate_overlap_score(gt, pred) == 100.0

    def test_scattered_partial_overlap(self):
        gt = ['a', 'b', 'c', 'd']
        pred = ['x', 'a', 'y', 'b', 'z', 'c']
        # LCS = 1 (only contiguous match)
        assert contiguous_overlap_length(gt, pred) == 1
        # Aggregate overlap: a, b, c match = 3/4 = 75%
        assert aggregate_overlap_score(gt, pred) == 75.0

    def multiple_subsequences(self):
        gt = ['a', 'b', 'c', 'd', 'e', 'f']
        pred = ['a', 'b', 'f', 'e', 'c', 'd']
        assert contiguous_overlap_length(gt, pred) == 33.33
        assert aggregate_overlap_score(gt, pred) == 66.67


class TestMatchAndAvg(unittest.TestCase):

    def test_exact_match(self):
        gt = [["a", "b", "c"], ["x", "y", "z"]]
        pred = [["a", "b", "c"], ["x", "y", "z"]]
        self.assertAlmostEqual(match_and_avg(pred, gt, contiguous_overlap_score), 100.0)
        self.assertAlmostEqual(match_and_avg(pred, gt, aggregate_overlap_score), 100.0)
        self.assertAlmostEqual(match_and_avg(pred, gt, prefix_len), 3.0)

    def test_order_swapped(self):
        gt = [["a", "b", "c"], ["x", "y", "z"]]
        pred = [["x", "y", "z"], ["a", "b", "c"]]  # Swapped order but each trajectory matches. We pair each GT seq with best match pred seq
        self.assertAlmostEqual(match_and_avg(pred, gt, contiguous_overlap_score), 100.0)
        self.assertAlmostEqual(match_and_avg(pred, gt, aggregate_overlap_score), 100.0)
        self.assertAlmostEqual(match_and_avg(pred, gt, prefix_len), 3.0)

    def test_partial_match(self):
        gt = [["a", "b", "c"], ["d", "e", "f"]]
        pred = [["a", "b", "x"], ["d", "e", "x"]]
        self.assertAlmostEqual(match_and_avg(pred, gt, contiguous_overlap_score), 66.666, delta=0.1)
        self.assertAlmostEqual(match_and_avg(pred, gt, aggregate_overlap_score), 66.666, delta=0.1)
        self.assertAlmostEqual(match_and_avg(pred, gt, prefix_len), 2.0)

    def test_no_overlap(self):
        gt = [["a", "b", "c"]]
        pred = [["x", "y", "z"]]
        self.assertEqual(match_and_avg(pred, gt, contiguous_overlap_score), 0.0)
        self.assertEqual(match_and_avg(pred, gt, aggregate_overlap_score), 0.0)
        self.assertEqual(match_and_avg(pred, gt, prefix_len), 0.0)

    def test_minimal_overlap(self):
        gt = [["a", "b", "c"], ["d", "e", "f"]]
        pred = [["x", "b", "y"], ["z", "e", "w"]]
    
        # prefix_len: no common prefix (first token is already different)
        self.assertAlmostEqual(match_and_avg(pred, gt, prefix_len), 0.0)
    
        # longest common overlap is just b for first traj and just e for second.
        ## ((1 / 3) * 100 + (1 / 3) * 100) /2 = 33.33
        self.assertAlmostEqual(match_and_avg(pred, gt, contiguous_overlap_score), 33.33)
    
        # aggregate_overlap_score: each pair shares 1 token → 1/3 = 33.33%, avg of both = 33.33%
        self.assertAlmostEqual(match_and_avg(pred, gt, aggregate_overlap_score), 33.33, delta=0.1)

    def test_one_perfect_one_wrong(self):
        gt = [["a", "b", "c"], ["x", "y", "z"]]
        pred = [["a", "b", "c"], ["m", "n", "o"]]  # One perfect, one totally wrong
    
        # prefix_len:
        # - perfect: 3
        # - totally different: 0
        # avg = (3 + 0) / 2 = 1.5
        self.assertAlmostEqual(match_and_avg(pred, gt, prefix_len), 1.5)
    
        # contiguous_overlap_score:
        # - perfect: 100%
        # - totally different: 0%
        # avg = 50%
        self.assertAlmostEqual(match_and_avg(pred, gt, contiguous_overlap_score), 50.0)
    
        # aggregate_overlap_score:
        # - perfect: 100%
        # - totally different: 0%
        # avg = 50%
        self.assertAlmostEqual(match_and_avg(pred, gt, aggregate_overlap_score), 50.0)


    def test_more_preds_than_gt(self):
        gt = [["a", "b", "c"]]
        pred = [["a", "b", "c"], ["x", "y", "z"]]
        self.assertEqual(match_and_avg(pred, gt, prefix_len), 3.0)

    def test_more_gt_than_preds(self):
        gt = [["a", "b", "c"], ["x", "y", "z"]]
        pred = [["a", "b", "c"]]
        self.assertAlmostEqual(match_and_avg(pred, gt, contiguous_overlap_score), 100.0)

    def test_empty_inputs(self):
        self.assertEqual(match_and_avg([], [], prefix_len), 0.0)
        self.assertEqual(match_and_avg([], [["a"]], prefix_len), 0.0)
        self.assertEqual(match_and_avg([["a"]], [], prefix_len), 0.0)

    def test_identical_prefix_different_suffix(self):
        gt = [["a", "b", "c"]]
        pred = [["a", "b", "x"]]
        self.assertEqual(match_and_avg(pred, gt, prefix_len), 2)
        self.assertAlmostEqual(match_and_avg(pred, gt, contiguous_overlap_score), 66.666, delta=0.1)
        self.assertAlmostEqual(match_and_avg(pred, gt, aggregate_overlap_score), 66.666, delta=0.1)


class TestEvaluateToolParamOverlap(unittest.TestCase):

    def test_perfect_match(self):
        pred_tools = ["ToolA", "ToolB"]
        pred_steps = [
            ("ToolA", [("param1", "val1")]),
            ("ToolB", [("param2", "val2")])
        ]
        gt_tools = ["ToolA", "ToolB"]
        gt_steps = [
            ("ToolA", [("param1", "val1")]),
            ("ToolB", [("param2", "val2")])
        ]

        result = evaluate_overlap_tool_and_param(pred_tools, pred_steps, gt_tools, gt_steps)

        for k, v in result.items():
            self.assertAlmostEqual(v, 100.0, msg=f"{k} failed")

    def test_partial_match(self):
        pred_tools = ["ToolA", "ToolC"]
        pred_steps = [
            ("ToolA", [("param1", "val1")]),
            ("ToolC", [("paramX", "valX")])
        ]
        gt_tools = ["ToolA", "ToolB"]
        gt_steps = [
            ("ToolA", [("param1", "val1")]),
            ("ToolB", [("param2", "val2")])
        ]

        result = evaluate_overlap_tool_and_param(pred_tools, pred_steps, gt_tools, gt_steps)
        
        self.assertEqual(result["prefix_percentage_tools"], 50.0)
        self.assertEqual(result["lcs_percentage_tools"], 50.0)
        # Params
        self.assertEqual(result["prefix_percentage_params"], 50.0)
        self.assertEqual(result["lcs_percentage_params"], 50.0)

    def test_no_match(self):
        pred_tools = ["ToolX", "ToolY"]
        pred_steps = [
            ("ToolX", [("paramX", "valX")]),
            ("ToolY", [("paramY", "valY")])
        ]
        gt_tools = ["ToolA", "ToolB"]
        gt_steps = [
            ("ToolA", [("param1", "val1")]),
            ("ToolB", [("param2", "val2")])
        ]

        result = evaluate_overlap_tool_and_param(pred_tools, pred_steps, gt_tools, gt_steps)
        for k, v in result.items():
            self.assertEqual(v, 0.0, msg=f"{k} should be 0")

    def test_empty_prediction(self):
        pred_tools = []
        pred_steps = []
        gt_tools = ["ToolA", "ToolB"]
        gt_steps = [
            ("ToolA", [("param1", "val1")]),
            ("ToolB", [("param2", "val2")])
        ]

        result = evaluate_overlap_tool_and_param(pred_tools, pred_steps, gt_tools, gt_steps)
        for k, v in result.items():
            self.assertEqual(v, 0.0)

    def test_empty_ground_truth(self):
        pred_tools = ["ToolA"]
        pred_steps = [("ToolA", [("param1", "val1")])]
        gt_tools = []
        gt_steps = []

        result = evaluate_overlap_tool_and_param(pred_tools, pred_steps, gt_tools, gt_steps)
        for k, v in result.items():
            self.assertEqual(v, 0.0)

    def test_order_mismatch(self):
        pred_tools = ["ToolB", "ToolA"]
        pred_steps = [
            ("ToolB", [("param2", "val2")]),
            ("ToolA", [("param1", "val1")])
        ]
        gt_tools = ["ToolA", "ToolB"]
        gt_steps = [
            ("ToolA", [("param1", "val1")]),
            ("ToolB", [("param2", "val2")])
        ]
    
        result = evaluate_overlap_tool_and_param(pred_tools, pred_steps, gt_tools, gt_steps)
    
        # Tools
        self.assertEqual(result["prefix_percentage_tools"], 0.0)
        self.assertEqual(result["lcs_percentage_tools"], 50.0)
    
        # Params
        self.assertEqual(result["prefix_percentage_params"], 0.0)
        self.assertEqual(result["lcs_percentage_params"], 50.0)

    def test_extra_predicted_steps(self):
        pred_tools = ["ToolA", "ToolB", "ToolC"]
        pred_steps = [
            ("ToolA", [("param1", "val1")]),
            ("ToolB", [("param2", "val2")]),
            ("ToolC", [("param3", "val3")])
        ]
        gt_tools = ["ToolA", "ToolB"]
        gt_steps = [
            ("ToolA", [("param1", "val1")]),
            ("ToolB", [("param2", "val2")])
        ]

        result = evaluate_overlap_tool_and_param(pred_tools, pred_steps, gt_tools, gt_steps)

        self.assertAlmostEqual(result["prefix_percentage_tools"], 100.0)
        self.assertEqual(result["lcs_percentage_tools"], 100.0)
        self.assertEqual(result["prefix_percentage_params"], 100.0)


class TestComputePRF(unittest.TestCase):
    def test_perfect_precision_recall(self):
        # Perfect precision and recall
        precision, recall, f1 = compute_prf(tp=10, fp=0, fn=0)
        self.assertEqual(precision, 1.0)
        self.assertEqual(recall, 1.0)
        self.assertEqual(f1, 1.0)

    def test_zero_tp(self):
        # No true positives, precision and recall should be zero
        precision, recall, f1 = compute_prf(tp=0, fp=5, fn=3)
        self.assertEqual(precision, 0.0)
        self.assertEqual(recall, 0.0)
        self.assertEqual(f1, 0.0)

    def test_zero_fp(self):
        # No false positives, precision should be 1 if tp > 0
        precision, recall, f1 = compute_prf(tp=5, fp=0, fn=3)
        self.assertEqual(precision, 1.0)
        self.assertAlmostEqual(recall, 5 / (5 + 3))
        self.assertAlmostEqual(f1, 2 * precision * recall / (precision + recall))

    def test_zero_fn(self):
        # No false negatives, recall should be 1 if tp > 0
        precision, recall, f1 = compute_prf(tp=5, fp=3, fn=0)
        self.assertAlmostEqual(precision, 5 / (5 + 3))
        self.assertEqual(recall, 1.0)
        self.assertAlmostEqual(f1, 2 * precision * recall / (precision + recall))

    def test_zero_tp_fp_fn(self):
        # All counts zero should yield zero scores without error
        precision, recall, f1 = compute_prf(tp=0, fp=0, fn=0)
        self.assertEqual(precision, 0.0)
        self.assertEqual(recall, 0.0)
        self.assertEqual(f1, 0.0)

    def test_general_case(self):
        precision, recall, f1 = compute_prf(tp=3, fp=2, fn=1)
        expected_precision = 3 / (3 + 2)
        expected_recall = 3 / (3 + 1)
        expected_f1 = 2 * expected_precision * expected_recall / (expected_precision + expected_recall)
        self.assertAlmostEqual(precision, expected_precision)
        self.assertAlmostEqual(recall, expected_recall)
        self.assertAlmostEqual(f1, expected_f1)


class TestEvaluateToolAndParamPRF(unittest.TestCase):

    def test_perfect_match(self):
        pred_tools = ["ToolA", "ToolB"]
        pred_steps = [
            ("ToolA", [("param1", "val1")]),
            ("ToolB", [("param2", "val2")])
        ]
        gt_tools = ["ToolA", "ToolB"]
        gt_steps = [
            ("ToolA", [("param1", "val1")]),
            ("ToolB", [("param2", "val2")])
        ]

        results = evaluate_tool_and_param_prf(pred_tools, pred_steps, gt_tools, gt_steps)

        self.assertEqual(results['tool_precision'], 1.0)
        self.assertEqual(results['tool_recall'], 1.0)
        self.assertEqual(results['tool_f1'], 1.0)
        self.assertEqual(results['param_precision'], 1.0)
        self.assertEqual(results['param_recall'], 1.0)
        self.assertEqual(results['param_f1'], 1.0)

    def test_tool_mismatch(self):
        pred_tools = ["ToolB", "ToolC"]
        pred_steps = [
            ("ToolB", [("param2", "val2")]),
            ("ToolC", [("param3", "val3")])
        ]
        gt_tools = ["ToolA", "ToolB"]
        gt_steps = [
            ("ToolA", [("param1", "val1")]),
            ("ToolB", [("param2", "val2")])
        ]

        results = evaluate_tool_and_param_prf(pred_tools, pred_steps, gt_tools, gt_steps)

        # Tool-level: TP=1 (ToolB), FP=1 (ToolC), FN=1 (ToolA)
        self.assertAlmostEqual(results['tool_precision'], 0.5)  # 1/(1+1)
        self.assertAlmostEqual(results['tool_recall'], 0.5)     # 1/(1+1)
        self.assertAlmostEqual(results['tool_f1'], 0.5)         # harmonic mean of 0.5 and 0.5

        # Param-level: Only ("ToolB","param2","val2") matches
        self.assertAlmostEqual(results['param_precision'], 0.5)  # 1/(1+1)
        self.assertAlmostEqual(results['param_recall'], 0.5)     # 1/(1+1)
        self.assertAlmostEqual(results['param_f1'], 0.5)

    def test_empty_predictions(self):
        pred_tools = []
        pred_steps = []
        gt_tools = ["ToolA"]
        gt_steps = [("ToolA", [("param1", "val1")])]

        results = evaluate_tool_and_param_prf(pred_tools, pred_steps, gt_tools, gt_steps)

        self.assertEqual(results['tool_precision'], 0.0)
        self.assertEqual(results['tool_recall'], 0.0)
        self.assertEqual(results['tool_f1'], 0.0)
        self.assertEqual(results['param_precision'], 0.0)
        self.assertEqual(results['param_recall'], 0.0)
        self.assertEqual(results['param_f1'], 0.0)

    def test_duplicate_tools_and_params(self):
        pred_tools = ["ToolA", "ToolA", "ToolB"]
        pred_steps = [
            ("ToolA", [("param1", "val1"), ("param1", "val1")]),  # duplicated param in pred
            ("ToolB", [("param2", "val2")])
        ]
        gt_tools = ["ToolA", "ToolB"]
        gt_steps = [
            ("ToolA", [("param1", "val1")]),
            ("ToolB", [("param2", "val2")])
        ]
    
        results = evaluate_tool_and_param_prf(pred_tools, pred_steps, gt_tools, gt_steps)
    
        # Tool-level:
        # TP = min counts per tool: ToolA: min(2,1)=1, ToolB: min(1,1)=1 => 2
        # FP = sum(pred - gt): ToolA: 2-1=1, ToolB: 1-1=0 => 1
        # FN = sum(gt - pred): ToolA: 1-2=0, ToolB: 1-1=0 => 0
        self.assertAlmostEqual(results['tool_precision'], 2/3)  # 2 TP / (2 TP + 1 FP)
        self.assertAlmostEqual(results['tool_recall'], 1.0)    # 2 TP / (2 TP + 0 FN)
        
        # Param-level:
        # GT params counts: ToolA-param1-val1 x1, ToolB-param2-val2 x1
        # Pred params counts: ToolA-param1-val1 x2, ToolB-param2-val2 x1
        # TP = sum min counts = 1 + 1 = 2
        # FP = total pred (3) - TP (2) = 1
        # FN = total gt (2) - TP (2) = 0
        self.assertAlmostEqual(results['param_precision'], 2/3)  # 2 TP / (2 TP + 1 FP)
        self.assertAlmostEqual(results['param_recall'], 1.0)    # 2 TP / (2 TP + 0 FN)

    def test_parameter_value_mismatch(self):
        pred_tools = ["ToolA"]
        pred_steps = [("ToolA", [("param1", "valX")])]
        gt_tools = ["ToolA"]
        gt_steps = [("ToolA", [("param1", "val1")])]

        results = evaluate_tool_and_param_prf(pred_tools, pred_steps, gt_tools, gt_steps)

        # Tool-level perfect match
        self.assertEqual(results['tool_precision'], 1.0)
        self.assertEqual(results['tool_recall'], 1.0)
        self.assertEqual(results['tool_f1'], 1.0)

        # Param-level no match (param value mismatch)
        self.assertEqual(results['param_precision'], 0.0)
        self.assertEqual(results['param_recall'], 0.0)
        self.assertEqual(results['param_f1'], 0.0)

def test_evaluate_single_trajectory(monkeypatch):
    # Mock the dependencies to isolate the function behavior
    
    def mock_evaluate_tool_and_param_prf(p_tools, p_steps, g_tools, g_steps):
        return {
            'tool_precision': 0.8,
            'tool_recall': 0.75,
            'tool_f1': 0.77,
            'param_precision': 0.85,
            'param_recall': 0.80,
            'param_f1': 0.82
        }

    def mock_evaluate_overlap_tool_and_param(p_tools, p_steps, g_tools, g_steps):
        return {
            'lcs_percentage_tools': 0.6,
            'lcs_percentage_params': 0.65,
            'prefix_percentage_tools': 0.7,
            'prefix_percentage_params': 0.75
        }

    # Patch the real functions with mocks
    monkeypatch.setattr("eval.evaluate_tool_and_param_prf", mock_evaluate_tool_and_param_prf)
    monkeypatch.setattr("eval.evaluate_overlap_tool_and_param", mock_evaluate_overlap_tool_and_param)

    # Test data
    p_norm = ["some", "normalized", "output"]
    g_norm = ["ground", "truth"]
    p_tools = ["ToolA", "ToolB"]
    p_steps = [("ToolA", [("param1", "val1")]), ("ToolB", [("param2", "val2")])]
    g_tools = ["ToolA", "ToolB"]
    g_steps = [("ToolA", [("param1", "val1")]), ("ToolB", [("param2", "val2")])]

    results = evaluate_single_trajectory(p_norm, g_norm, p_tools, p_steps, g_tools, g_steps)

    assert results['tool_precision'] == 0.8
    assert results['tool_recall'] == 0.75
    assert results['tool_f1'] == 0.77
    assert results['param_precision'] == 0.85
    assert results['param_recall'] == 0.80
    assert results['param_f1'] == 0.82
    assert results['lcs_percentage_tools'] == 0.6
    assert results['lcs_percentage_params'] == 0.65
    assert results['prefix_percentage_tools'] == 0.7
    assert results['prefix_percentage_params'] == 0.75

    # Test incorrect_output_format_returned case - string
    p_norm = "incorrect_output_format_returned"
    results = evaluate_single_trajectory(p_norm, g_norm, p_tools, p_steps, g_tools, g_steps)
    for key in results:
        assert results[key] == 0.0

    # Test incorrect_output_format_returned case - list containing string
    p_norm = ["some", "incorrect_output_format_returned", "here"]
    results = evaluate_single_trajectory(p_norm, g_norm, p_tools, p_steps, g_tools, g_steps)
    for key in results:
        assert results[key] == 0.0


class TestEvaluateCell(unittest.TestCase):
    def setUp(self):
        # Patch dependencies before each test
        patcher1 = patch('eval.exact_match', side_effect=lambda gt, pred: gt == pred)
        patcher2 = patch('eval.trajectory_count_agreement', side_effect=lambda pred, gt: (None, None, 1.0 if len(pred) == len(gt) else 0.0))
        patcher3 = patch('eval.prepare_traj', side_effect=lambda x: (x, [step['tool'] for step in x], x))
        patcher4 = patch('eval.match_and_avg', side_effect=self.mock_match_and_avg)
        patcher5 = patch('eval.evaluate_single_trajectory', side_effect=self.mock_evaluate_single_trajectory)

        self.mock_exact_match = patcher1.start()
        self.mock_trajectory_count_agreement = patcher2.start()
        self.mock_prepare_traj = patcher3.start()
        self.mock_match_and_avg = patcher4.start()
        self.mock_evaluate_single_trajectory = patcher5.start()

        self.addCleanup(patcher1.stop)
        self.addCleanup(patcher2.stop)
        self.addCleanup(patcher3.stop)
        self.addCleanup(patcher4.stop)
        self.addCleanup(patcher5.stop)

    def mock_match_and_avg(self, pred_tools_seqs, gt_tools_seqs, scorer, return_matches=False):
        if return_matches:
            return list(zip(range(min(len(pred_tools_seqs), len(gt_tools_seqs))),
                            range(min(len(pred_tools_seqs), len(gt_tools_seqs)))))
        else:
            if not pred_tools_seqs or not gt_tools_seqs:
                return 0.0
            total = 0
            count = 0
            for p, g in zip(pred_tools_seqs, gt_tools_seqs):
                total += scorer(p, g)
                count += 1
            return total / count if count > 0 else 0.0

    def mock_evaluate_single_trajectory(self, p_norm, g_norm, p_tools, p_steps, g_tools, g_steps):
        return {
            'precision': len(p_tools) / 10,
            'recall': len(g_tools) / 10,
            'f1': (len(p_tools) + len(g_tools)) / 20,
            'exact_match': p_tools == g_tools,
            'lcs': min(len(p_tools), len(g_tools)) / 10,
            'prefix': min(len(p_tools), len(g_tools)) / 10,
            'aggregate': (len(p_tools) + len(g_tools)) / 20,
        }

    def test_empty_predicted_trajectory(self):
        pred = []
        gt = [{'tool': 'A'}, {'tool': 'B'}]  # non-empty GT
        result = evaluate_cell(pred, gt)
        self.assertFalse(result['exact_match'])
        self.assertEqual(result['perc_count'], 0.0)
        self.assertEqual(result['precision'], 0)

    def test_single_trajectory_exact_match(self):
        pred = [{'tool': 'A'}, {'tool': 'B'}, {'tool': 'C'}]
        gt = [{'tool': 'A'}, {'tool': 'B'}, {'tool': 'C'}]
        result = evaluate_cell(pred, gt)
        self.assertTrue(result['exact_match'])
        self.assertEqual(result['perc_count'], 1.0)
        self.assertEqual(result['precision'], 0.3)  # 3 / 10 as per mock_evaluate_single_trajectory

    def test_single_trajectory_partial_match(self):
        pred = [{'tool': 'A'}, {'tool': 'B'}, {'tool': 'X'}]
        gt = [{'tool': 'A'}, {'tool': 'B'}, {'tool': 'C'}]
        result = evaluate_cell(pred, gt)
        self.assertFalse(result['exact_match'])
        self.assertEqual(result['perc_count'], 1.0)
        # precision is len(pred)/10 = 3/10=0.3
        self.assertEqual(result['precision'], 0.3)

    def test_multiple_trajectories_equal_count(self):
        pred = [
            [{'tool': 'A'}, {'tool': 'B'}],
            [{'tool': 'C'}, {'tool': 'D'}]
        ]
        gt = [
            [{'tool': 'A'}, {'tool': 'B'}],
            [{'tool': 'C'}, {'tool': 'D'}]
        ]
        result = evaluate_cell(pred, gt)
        self.assertTrue(result['exact_match'])
        self.assertEqual(result['perc_count'], 1.0)
        # Precision is avg precision of each subtrajectory: (2/10 + 2/10)/2 = 0.2
        self.assertEqual(result['precision'], 0.2)

    def test_multiple_trajectories_mismatched_count(self):
        pred = [
            [{'tool': 'A'}, {'tool': 'B'}],
        ]
        gt = [
            [{'tool': 'A'}, {'tool': 'B'}],
            [{'tool': 'C'}, {'tool': 'D'}]
        ]
        result = evaluate_cell(pred, gt)
        self.assertFalse(result['exact_match'])
        self.assertEqual(result['perc_count'], 0.0)

    def test_trajectory_with_empty_subtrajectory(self):
        pred = [
            []
        ]
        gt = [
            []
        ]
        result = evaluate_cell(pred, gt)
        self.assertTrue(result['exact_match'])
        self.assertEqual(result['perc_count'], 1.0)
        # precision = 0 / 10 = 0
        self.assertEqual(result['precision'], 0)

    def test_non_list_inputs(self):
        pred = [{'tool': 'A'}, {'tool': 'B'}]
        gt = [{'tool': 'A'}, {'tool': 'B'}]
        result = evaluate_cell(pred, gt)
        self.assertTrue(result['exact_match'])
        self.assertEqual(result['perc_count'], 1.0)
        self.assertEqual(result['precision'], 0.2)  # 2/10

    def test_mismatched_tools_sequences(self):
        pred = [
            [{'tool': 'A'}, {'tool': 'B'}],
            [{'tool': 'X'}, {'tool': 'Y'}]
        ]
        gt = [
            [{'tool': 'A'}, {'tool': 'B'}],
            [{'tool': 'C'}, {'tool': 'D'}]
        ]
        result = evaluate_cell(pred, gt)
        self.assertFalse(result['exact_match'])
        self.assertEqual(result['perc_count'], 1.0)
        # precision = avg (2/10 + 2/10) = 0.2
        self.assertEqual(result['precision'], 0.2)

    def test_tools_order_matters(self):
        pred = [
            [{'tool': 'A'}, {'tool': 'B'}],
        ]
        gt = [
            [{'tool': 'B'}, {'tool': 'A'}],
        ]
        result = evaluate_cell(pred, gt)
        self.assertFalse(result['exact_match'])
        self.assertEqual(result['perc_count'], 1.0)
        self.assertEqual(result['precision'], 0.2)



class TestComputeMetrics(unittest.TestCase):
    def mock_safe_evaluate(pred, gt):
        # Return some fake metric values based on lengths of lists for easy testing
        return {
            'precision': len(pred) / 10,
            'recall': len(gt) / 10,
            'f1': (len(pred) + len(gt)) / 20,
            'exact_match': pred == gt,
            'lcs': min(len(pred), len(gt)) / 10,
            'prefix': min(len(pred), len(gt)) / 10,
            'aggregate': (len(pred) + len(gt)) / 20,
        }
    @patch('eval.safe_evaluate', side_effect=mock_safe_evaluate)
    def test_compute_metrics_multiple_pred_cols(self, mock_eval):
        # Setup DataFrame
        df = pd.DataFrame({
            'ground_truth_trajectory': [
                [{'tool': 'A'}, {'tool': 'B'}],
                [{'tool': 'C'}]
            ],
            'pred1': [
                [{'tool': 'A'}, {'tool': 'B'}],
                [{'tool': 'C'}, {'tool': 'D'}]
            ],
            'pred2': [
                [{'tool': 'A'}],
                [{'tool': 'C'}]
            ],
        })

        # Run function
        result = compute_metrics(df, ['pred1', 'pred2'])

        # Check original columns exist
        self.assertIn('ground_truth_trajectory', result.columns)
        self.assertIn('pred1', result.columns)
        self.assertIn('pred2', result.columns)

        # Check new metric columns with prefixes
        expected_metric_cols_pred1 = [
            'pred1_precision', 'pred1_recall', 'pred1_f1', 
            'pred1_exact_match', 'pred1_lcs', 'pred1_prefix', 'pred1_aggregate'
        ]
        expected_metric_cols_pred2 = [
            'pred2_precision', 'pred2_recall', 'pred2_f1', 
            'pred2_exact_match', 'pred2_lcs', 'pred2_prefix', 'pred2_aggregate'
        ]

        for col in expected_metric_cols_pred1 + expected_metric_cols_pred2:
            self.assertIn(col, result.columns)

        # Check that metric values are correctly computed for first row pred1
        # pred1 first row length = 2, gt length = 2
        self.assertEqual(result.loc[0, 'pred1_precision'], 2 / 10)
        self.assertEqual(result.loc[0, 'pred1_recall'], 2 / 10)
        self.assertEqual(result.loc[0, 'pred1_exact_match'], True)

        # Check pred2 first row, pred length = 1, gt length = 2, no exact match
        self.assertEqual(result.loc[0, 'pred2_precision'], 1 / 10)
        self.assertEqual(result.loc[0, 'pred2_recall'], 2 / 10)
        self.assertEqual(result.loc[0, 'pred2_exact_match'], False)

        # Also check second row for pred1
        # pred1 length = 2, gt length = 1, no exact match
        self.assertEqual(result.loc[1, 'pred1_precision'], 2 / 10)
        self.assertEqual(result.loc[1, 'pred1_recall'], 1 / 10)
        self.assertEqual(result.loc[1, 'pred1_exact_match'], False)
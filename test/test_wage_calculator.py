# SPDX-FileCopyrightText: 2026 Ayaka Wakida
# SPDX-License-Identifier: BSD-3-Clause

"""Unit and communication tests for shift_wage_calc."""

import time

import rclpy
from rclpy.executors import SingleThreadedExecutor
from shift_wage_calc import wage_calculator
from std_msgs.msg import String


def test_normal_shift():
    """Verify calculation for a daytime shift with no break."""
    assert wage_calculator.calculate_wage('09:00 14:00 1200') == (
        'normal=5.00h, night=0.00h, break=0m, total=6000JPY'
    )


def test_night_and_six_hour_boundary():
    """Verify night allowance and zero break at exactly 6 hours."""
    assert wage_calculator.calculate_wage('18:00 24:00 1200') == (
        'normal=4.00h, night=2.00h, break=0m, total=7800JPY'
    )


def test_overnight_with_break():
    """Verify overnight wrap-around and 45-minute break deduction."""
    assert wage_calculator.calculate_wage('20:00 03:00 1200') == (
        'normal=1.25h, night=5.00h, break=45m, total=9000JPY'
    )


def test_eight_and_nine_hour_breaks():
    """Verify 45m break at 8 hours and 60m break over 8 hours."""
    assert wage_calculator.calculate_wage('09:00 17:00 1000') == (
        'normal=7.25h, night=0.00h, break=45m, total=7250JPY'
    )
    assert wage_calculator.calculate_wage('09:00 18:00 1000') == (
        'normal=8.00h, night=0.00h, break=60m, total=8000JPY'
    )


def test_night_only_break_deduction():
    """Verify break spills into night hours when no normal hours exist."""
    assert wage_calculator.calculate_wage('22:00 05:00 1200') == (
        'normal=0.00h, night=6.25h, break=45m, total=9375JPY'
    )


def test_invalid_inputs():
    """Verify invalid messages return errors without crashing."""
    assert wage_calculator.calculate_wage('18:00 22:00') == (
        'Error: Expected format "HH:MM HH:MM hourly_wage"'
    )
    assert wage_calculator.calculate_wage('1800 22:00 1200').startswith(
        'Error: Invalid input'
    )
    assert wage_calculator.calculate_wage('18:60 22:00 1200').startswith(
        'Error: Invalid input'
    )
    assert wage_calculator.calculate_wage('18:00 22:00 abc').startswith(
        'Error: Invalid input'
    )
    assert wage_calculator.calculate_wage('18:00 22:00 -100') == (
        'Error: hourly_wage must be non-negative'
    )
    assert wage_calculator.calculate_wage('00:00 25:00 1200') == (
        'Error: shift length cannot exceed 24 hours'
    )


def test_node_pub_sub():
    """Verify pub/sub communication through WageCalculatorNode."""
    rclpy.init()
    calc_node = wage_calculator.WageCalculatorNode()
    test_node = rclpy.create_node('test_wage_listener')
    received = []

    sub = test_node.create_subscription(
        String,
        'wage_result',
        lambda msg: received.append(msg.data),
        10,
    )
    pub = test_node.create_publisher(String, 'shift_input', 10)

    executor = SingleThreadedExecutor()
    executor.add_node(calc_node)
    executor.add_node(test_node)

    try:
        deadline = time.time() + 5.0
        last_pub = 0.0
        while time.time() < deadline and not received:
            now = time.time()
            if (
                now - last_pub >= 0.2
                and pub.get_subscription_count() > 0
                and sub.get_publisher_count() > 0
            ):
                msg = String()
                msg.data = '18:00 24:00 1200'
                pub.publish(msg)
                last_pub = now
            executor.spin_once(timeout_sec=0.1)
    finally:
        test_node.destroy_subscription(sub)
        test_node.destroy_publisher(pub)
        executor.remove_node(calc_node)
        executor.remove_node(test_node)
        calc_node.destroy_node()
        test_node.destroy_node()
        rclpy.try_shutdown()

    assert received
    assert received[0] == (
        'normal=4.00h, night=2.00h, break=0m, total=7800JPY'
    )

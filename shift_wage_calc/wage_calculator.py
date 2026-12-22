# SPDX-FileCopyrightText: 2026 Ayaka Wakida
# SPDX-License-Identifier: BSD-3-Clause

"""ROS 2 node that calculates part-time shift wages including night allowance."""

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import String


def parse_time_to_minutes(time_str: str) -> int:
    """Convert HH:MM string to minutes from midnight (supports >= 24:00)."""
    parts = time_str.split(':')
    if len(parts) != 2:
        raise ValueError('time format must be HH:MM')
    hours = int(parts[0])
    minutes = int(parts[1])
    if hours < 0 or hours > 48 or minutes < 0 or minutes >= 60:
        raise ValueError('time out of range')
    return hours * 60 + minutes


def calculate_wage(text: str) -> str:
    """Calculate total wage from '<start> <end> <hourly_wage>' string."""
    tokens = text.strip().split()
    if len(tokens) != 3:
        return 'Error: Expected format "HH:MM HH:MM hourly_wage"'

    try:
        start_min = parse_time_to_minutes(tokens[0])
        end_min = parse_time_to_minutes(tokens[1])
        hourly_wage = int(tokens[2])
    except ValueError as err:
        return f'Error: Invalid input ({err})'

    if hourly_wage < 0:
        return 'Error: hourly_wage must be non-negative'

    if end_min <= start_min:
        end_min += 24 * 60

    total_min = end_min - start_min
    if total_min > 24 * 60:
        return 'Error: shift length cannot exceed 24 hours'

    # Count normal vs late-night (22:00 - 05:00) minutes
    night_min = 0
    for minute in range(start_min, end_min):
        mod = minute % (24 * 60)
        if mod >= 22 * 60 or mod < 5 * 60:
            night_min += 1
    normal_min = total_min - night_min

    # Statutory break deduction (Japan Labor Standards Act)
    break_min = 0
    if total_min > 8 * 60:
        break_min = 60
    elif total_min > 6 * 60:
        break_min = 45

    # Deduct break from normal hours first, then night hours
    if normal_min >= break_min:
        normal_min -= break_min
    else:
        remaining = break_min - normal_min
        normal_min = 0
        night_min = max(0, night_min - remaining)

    normal_hours = normal_min / 60.0
    night_hours = night_min / 60.0
    total_wage = round(normal_hours * hourly_wage + night_hours * hourly_wage * 1.25)

    return (
        f'normal={normal_hours:.2f}h, night={night_hours:.2f}h, '
        f'break={break_min}m, total={total_wage}JPY'
    )


class WageCalculatorNode(Node):
    """Subscribe to /shift_input and publish wage summary to /wage_result."""

    def __init__(self):
        super().__init__('wage_calculator')
        self.subscription = self.create_subscription(
            String,
            'shift_input',
            self.listener_callback,
            10,
        )
        self.publisher = self.create_publisher(String, 'wage_result', 10)
        self.get_logger().info('wage_calculator node started.')

    def listener_callback(self, msg: String) -> None:
        result = calculate_wage(msg.data)
        out_msg = String()
        out_msg.data = result
        self.publisher.publish(out_msg)
        self.get_logger().info(f'Input: "{msg.data}" -> Output: "{result}"')


def main(args=None):
    rclpy.init(args=args)
    node = WageCalculatorNode()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()

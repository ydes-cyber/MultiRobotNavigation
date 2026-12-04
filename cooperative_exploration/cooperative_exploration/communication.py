"""Handle communication and status sharing between robots."""

from enum import Enum
from typing import List
import json
import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class GoalStatus(str, Enum):
    REACHED = 'reached'
    BLOCKED = 'blocked'
    CANCELED = 'canceled'

class RobotCommunication(Node):
    def __init__(self):
        super().__init__('robot_communication')
        # Create robot status subscribers.
        self.subs_status = {}

        # Create status publisher.
        self.pubs_status = {}

        # Track all expected robot IDs.
        self.expected_robot_ids = ["robot1", "robot2"]

        # Initialize communication timestamps.
        self.last_received_timestamps = {}
        
        # Initialize robot connection status.
        self.robot_connection = {}
        
        #Create a timer to periodically check robot connections.
        self.timer = self.create_timer(1.0, self.check_connections)
        # Initialize robot status dictionary.
        self.robot_status = {}
        current_time = self.get_clock().now().to_msg()
        for robot_id in self.expected_robot_ids:
            self.last_received_timestamps[robot_id] = current_time
            self.robot_connection[robot_id] = None
    
    def check_connections(self):
        """Check whether any robots have lost communication."""
        # Check for robots that have stopped communicating.
        mia_robots = self.detect_connection_loss(5.0)
        
    def publish_status(self, robot_id: str, status: dict) -> None:
        """Publish a robot's current status."""
        #Serialize status into JSON.
        msg = String()
        msg.data = json.dumps(status)

        #Publish String message.
        publisher = self.pubs_status.get(robot_id) # find publisher for this robot
        if publisher is None:
            return
        publisher.publish(msg)

    def get_status(self, msg: String) -> None:
        """Receive another robot's status."""
        if not self.validate_message(msg.data):
            return

        # Decode JSON message.
        status = json.loads(msg.data)

        # Get Robot ID for message.
        robot_id = status.get("robot_id")
        if robot_id not in self.expected_robot_ids:
            return

        # Update stored robot status.
        self.robot_status[robot_id] = status

        # Record the latest communication timestamp.
        self.record_timestamp(robot_id)

        # Check whether the robot has reconnected.
        if self.robot_connection[robot_id] == False:
            self.get_logger().info(robot_id + " has reconnected.")

        self.robot_connection[robot_id] = True

    def validate_message(self, message: str) -> bool:
        """Validate incoming communication data."""
        #Decode JSON message.
        try:
            data = json.loads(message)
        except json.JSONDecodeError:
            return False
        if not isinstance(data, dict):
            return False
        # Check goal correlation ID and reached, blocked or canceled status.
        robot_id =data.get("robot_id")
        goal_id =data.get("goal_id")
        status = data.get("status")

        if not robot_id or not goal_id or not status:
            return False

        if status not in (GoalStatus.REACHED, GoalStatus.BLOCKED, GoalStatus.CANCELED):
            return False

        return True

    def record_timestamp(self, robot_id: str) -> None:
        """Record the latest communication time."""
        #Store timestamp.
        recorded_time = self.get_clock().now().to_msg()
        self.last_received_timestamps[robot_id] = recorded_time

    def calculate_latency(self, sent_time) -> float:
        """Calculate communication delay."""
        #Compare current and sent timestamps.
        passed_time = self.get_clock().now().to_msg()
        delay = (passed_time.sec - sent_time.sec) + (passed_time.nanosec - sent_time.nanosec) * 1e-9
        return delay

    def detect_connection_loss(self, timeout: float) -> List[str]:
        
        """Identify robots that have stopped communicating."""
            # Compare last received timestamps.
        passed_time = self.get_clock().now().nanoseconds * 1e-9
        mia_robots = []

        for robot_id in self.expected_robot_ids:
            last_time = self.last_received_timestamps[robot_id]
            last_time = last_time.sec + last_time.nanosec * 1e-9

            if (passed_time - last_time) > timeout:
                mia_robots.append(robot_id)

                # Only report a new disconnection once.
                if self.robot_connection[robot_id] != False:
                    self.get_logger().warning(robot_id + " has lost communication.")

                self.robot_connection[robot_id] = False

        return mia_robots

def main(args=None):
    rclpy.init(args=args)
    node = RobotCommunication()

    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

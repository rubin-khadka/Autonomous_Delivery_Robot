#!/usr/bin/env python3


import sys
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from action_msgs.msg import GoalStatus

from nav2_msgs.action import NavigateToPose
from geometry_msgs.msg import Point, Quaternion, Twist

class goal_manager_c(Node):

	def __init__(self):
		super().__init__('goal_manager')

		self.nav_to_pose_client = ActionClient(self, NavigateToPose, 'navigate_to_pose')


		self.sub = self.create_subscription(Twist, '/cmd_vel_nav', self.sub_callback, 10)
		self.pub = self.create_publisher(Twist, '/prius/cmd_vel', 1)


	def sub_callback(self, msg):
		print('lin x: ', msg.linear.x)
		print('ang z: ', msg.angular.z)
		self.pub.publish(msg)


def main():

	rclpy.init()
	twist_sub = twist_sub_c()
	try:
		rclpy.spin(twist_sub)
	except KeyboardInterrupt:
		pass
	twist_sub.destroy_node()
	rclpy.shutdown()


if __name__ == '__main__':
	main()
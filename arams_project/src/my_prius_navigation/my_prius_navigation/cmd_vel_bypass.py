#!/usr/bin/env python3


import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

class twist_sub_c(Node):

	def __init__(self):
		super().__init__('cmd_vel_bypass')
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
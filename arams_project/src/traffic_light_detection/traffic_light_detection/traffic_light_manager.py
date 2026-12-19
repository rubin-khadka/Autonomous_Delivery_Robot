import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import Twist

class TrafficLightManagerNode(Node):
    def __init__(self):
        super().__init__('traffic_light_manager')
        self.subscription = self.create_subscription(
            String,
            'traffic_light_color',
            self.traffic_light_callback,
            10
        )
        self.publisher_cmd_vel = self.create_publisher(Twist, '/prius/cmd_vel', 10)
        self.car_moving = False


def main(args=None):
    rclpy.init(args=args)
    node = TrafficLightManagerNode()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()

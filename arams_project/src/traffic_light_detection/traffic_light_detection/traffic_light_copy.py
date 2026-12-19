#!/usr/bin/env python3

import os
import rclpy
from rclpy.node import Node
import cv2

import sys
sys.path.append(os.path.expanduser('/home/rubin/darknet/')) 
import darknet

from cv_bridge import CvBridge
from sensor_msgs.msg import Image
from std_msgs.msg import Header
from cv_bridge import CvBridge

class TrafficLightDetectionNode(Node):
    def __init__(self):
        super().__init__('traffic_light_detection')

        self.network, self.class_names, _ = darknet.load_network(
            "/home/rubin/arams_project/src/traffic_light_detection/weights/yolov4-tiny.cfg",
            "/home/rubin/arams_project/src/traffic_light_detection/weights/arams.data",
            "/home/rubin/arams_project/src/traffic_light_detection/weights/yolov4-tiny.weights",
            batch_size=1
        )

        self.cv_bridge = CvBridge()

        self.image_sub = self.create_subscription(
            Image,
            '/prius/front_camera/image_raw',  
            self.image_callback,
            qos_profile=10
        )

        self.traffic_light_roi_pub = self.create_publisher(Image, 'traffic_light_roi', qos_profile=10)

        self.image_transport_pub = self.create_publisher(Image, 'detected_traffic_light', qos_profile=10)

    def image_callback(self, msg):
        
        cv_image = self.cv_bridge.imgmsg_to_cv2(msg, desired_encoding='rgb8')

        detections = self.image_detection(cv_image)

        self.publish_detected_image(cv_image, detections, msg.header)


    def image_detection(self, image):

        img_height, img_width, _ = image.shape

        width = darknet.network_width(self.network)
        height = darknet.network_height(self.network)

        darknet_image = darknet.make_image(width, height, 3)
        thresh = 0.5

        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        image_resized = cv2.resize(image_rgb, (width, height), interpolation=cv2.INTER_LINEAR)

        resized_height, resized_width, _ = image_resized.shape

        darknet.copy_image_from_bytes(darknet_image, image_resized.tobytes())

        detections = darknet.detect_image(self.network, self.class_names, darknet_image, thresh=thresh)
        darknet.free_image(darknet_image)

        if detections:
            print(f"Number of detections: {len(detections)}")
            for idx, (label, confidence, bbox) in enumerate(detections):
                x, y, w, h = bbox

                width_scale = img_width / width
                height_scale = img_height / height

                x = int((x - w/2) * width_scale)
                y = int((y - h/2) * height_scale)
                w = int(w * width_scale)
                h = int(h * height_scale)

                print(f"Detection {idx + 1}:")
                print(f"  - Confidence: {confidence}")

            return detections
        else:
            #print("No traffic light detections.")
            return []

    def publish_detected_image(self, image, detections, header):

        img_height, img_width, _ = image.shape

        if detections:
            for idx, (label, confidence, bbox) in enumerate(detections):
                x, y, w, h = bbox
                x = int((x - w/2) * img_width / 416)
                y = int((y - h/2) * img_height / 416)
                w = int(w * img_width / 416)
                h = int(h * img_height / 416)

                # Draw bounding box on the image, draws blue box
                cv2.rectangle(image, (x, y), (x + w, y + h), (0, 0, 255), 2)

                roi = image[y:y + h, x:x + w]

                if roi.size > 0:
                    roi_msg = self.cv_bridge.cv2_to_imgmsg(roi, encoding='rgb8')

                    roi_msg.header = header

                    print(f"ROI Size: {roi.shape[0]}x{roi.shape[1]}")

                    self.traffic_light_roi_pub.publish(roi_msg)

        detected_msg = self.cv_bridge.cv2_to_imgmsg(image, encoding='rgb8')

        detected_msg.header = header

        self.image_transport_pub.publish(detected_msg)

def main(args=None):
    rclpy.init(args=args)
    node = TrafficLightDetectionNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from sensor_msgs.msg import Image

import cv2 as cv
from cv_bridge import CvBridge
import numpy as np
from functools import partial



color_hsv_tr_li_red_l = ( 0, 200, 200)
color_hsv_tr_li_red_h = ( 2, 255, 255)
color_hsv_tr_li_yel_l = (29, 200, 200)
color_hsv_tr_li_yel_h = (31, 255, 255)
color_hsv_tr_li_grn_l = (59, 200, 200)
color_hsv_tr_li_grn_h = (61, 255, 255)




class MySubscriberClass(Node):

    def __init__(self):
        super().__init__('trafic_light_detection')
        self.cv_bridge = CvBridge()
        self.subscrib_image = self.create_subscription(Image, "/camera/image_raw", self.callback_subscrib_image, 10)
        self.publish_string = self.create_publisher(String, "some_string", 1)


    def callback_subscrib_image(self, msg):
        frame = self.cv_bridge.imgmsg_to_cv2(msg, desired_encoding="passthrough")
        frame = cv.cvtColor(frame, cv.COLOR_RGB2BGR)

        frame = cv.GaussianBlur(frame,(3,3), 0)
        hsv = cv.cvtColor(frame, cv.COLOR_BGR2HSV)

        masks = [cv.inRange(hsv, color_hsv_tr_li_red_l, color_hsv_tr_li_red_h),
                 cv.inRange(hsv, color_hsv_tr_li_yel_l, color_hsv_tr_li_yel_h),
                 cv.inRange(hsv, color_hsv_tr_li_grn_l, color_hsv_tr_li_grn_h)]

        mask = cv.bitwise_or(masks[0], masks[1])
        mask = cv.bitwise_or(mask, masks[2])

        res = cv.bitwise_and(frame, frame, mask=mask)

        contour_red, _ = cv.findContours(mask[0], cv.RETR_TREE, cv.CHAIN_APPROX_SIMPLE)
        contour_yel, _ = cv.findContours(mask[1], cv.RETR_TREE, cv.CHAIN_APPROX_SIMPLE)
        contour_grn, _ = cv.findContours(mask[2], cv.RETR_TREE, cv.CHAIN_APPROX_SIMPLE)

        

        for contour in contour_yel:

            (x,y), r = cv.minEnclosingCircle(contour)
            center = (int(x), int(y))
            radius = int(r)
            cv.circle(res, center, radius, (255, 0, 0), 2)

        


        cv.imshow('res', res)
        cv.waitKey(1)


        mymsg = String()
        mymsg.data = "Hallo Moin "
        self.publish_string.publish(mymsg)


def main():

    rclpy.init()
    subscribernode = MySubscriberClass()
    try:
        rclpy.spin(subscribernode)
    except KeyboardInterrupt:
        pass
    subscribernode.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
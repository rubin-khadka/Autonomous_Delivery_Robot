#!/usr/bin/env python3

import os
import ctypes
import numpy as np
import cv2

class DarknetWrapper:
    def __init__(self):

        print("Initializing DarknetWrapper")

        # Get the absolute path to the libdarknet.so file
        lib_path = '/home/rubin/darknet/libdarknet.so'
        self.lib = ctypes.cdll.LoadLibrary(lib_path)

        # Load the YOLO model using Darknet functions
        config_file = '/home/rubin/arams_project/src/traffic_light_detection/weights/yolov4-tiny.cfg'
        weights_file = '/home/rubin/arams_project/src/traffic_light_detection/weights/yolov4-tiny.weights'
        print("Loading network...")

        self.net = self.load_network(config_file.encode('utf-8'), weights_file.encode('utf-8'), 0)
        print("Network loaded successfully.")

        # Read the class names from the provided file
        class_names_file = '/home/rubin/arams_project/src/traffic_light_detection/weights/arams_class.names'
        with open(class_names_file, 'r') as f:
            self.class_names = f.read().strip().split('\n')

    def load_network(self, config_path, weight_path, clear):
        print("Loading network from config:", config_path, "and weights:", weight_path)

        try:
            # Define the C function signature for loading the YOLO network
            self.lib.load_network.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_int]
            self.lib.load_network.restype = ctypes.c_void_p

            print("Before calling self.lib.load_network...")
            # Call the Darknet C function to load the network
            net = self.lib.load_network(config_path, weight_path, clear)
            print("After calling self.lib.load_network...")

            return net
        except Exception as e:
            print("Error during load_network:", e)
            return None


    def preprocess_image(self, image):

        print("Preprocessing image...")

        try:
            # Resize the image to the size expected by Darknet (modify this based on your YOLO model)
            resized_image = cv2.resize(image, (416, 416))

            # Convert the image from BGR to RGB format
            rgb_image = cv2.cvtColor(resized_image, cv2.COLOR_BGR2RGB)

            # Normalize the pixel values to the range [0, 1]
            normalized_image = rgb_image / 255.0

            # Convert the image to the format expected by Darknet (channels first, uint8)
            preprocessed_image = normalized_image.transpose((2, 0, 1))
            preprocessed_image = preprocessed_image.astype(np.float32)

            print("Image preprocessing completed.")
            return preprocessed_image

        except Exception as e:
            print("Error during image preprocessing:", e)
            return None

    def network_predict(self, net, image_data):
        print("Inside network_predict...")
        try:
            # Define the C function signature for the network_predict function
            self.lib.network_predict.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_float)]
            self.lib.network_predict.restype = ctypes.POINTER(ctypes.c_float)

            print("Before calling self.lib.network_predict...")
            print("net:", net)
            print("image_data:", image_data)
            # Call the Darknet C function to make predictions
            result = self.lib.network_predict(net, image_data)
            print("After calling self.lib.network_predict...")

            return result
        except Exception as e:
            print("Error during network_predict:", e)
            return None

    
    def detect_image(self, image):

        #Remove the preprocessing call from this method
        print("Detecting image...")

        # Convert the preprocessed_image to contiguous memory layout
        preprocessed_image = np.ascontiguousarray(image)

        try:
            print("Before calling network_predict...")
            # Call the Darknet C function to make predictions
            result = self.network_predict(self.net, preprocessed_image.ctypes.data_as(ctypes.POINTER(ctypes.c_float)))
            print("After calling network_predict...")

            print("Prediction result:", result)

            # Process the result to obtain the detected objects
            detections = self.process_darknet_output(result)

            print("Detected objects:", detections)

            # Extract the detected traffic light regions
            traffic_light_boxes = self.extract_traffic_light_regions(detections)

            print("Traffic light boxes:", traffic_light_boxes)

            return traffic_light_boxes

        except Exception as e:
            print("Error during detection:", e)
            return []

    def process_darknet_output(self, darknet_output):

        print("Processing Darknet output...")

        # Convert the result from C array to numpy array
        darknet_output = np.ctypeslib.as_array(darknet_output, shape=(1, 2535, 1))

        print("Darknet output shape:", darknet_output.shape)

        num_classes = len(self.class_names)

        detections = []
        for i in range(darknet_output[0].shape[0]):
            class_id = int(darknet_output[0][i][0])
            confidence = float(darknet_output[0][i][1])
            x, y, w, h = darknet_output[0][i][3:7]

            # Calculate the bounding box coordinates
            x_min = int((x - w / 2.0) * self.image_width)
            y_min = int((y - h / 2.0) * self.image_height)
            x_max = int((x + w / 2.0) * self.image_width)
            y_max = int((y + h / 2.0) * self.image_height)

            # Ensure the bounding box coordinates are within the image dimensions
            x_min = max(0, x_min)
            y_min = max(0, y_min)
            x_max = min(self.image_width - 1, x_max)
            y_max = min(self.image_height - 1, y_max)

            # Append the detection to the list
            detections.append({
                'class_id': class_id,
                'class_name': self.class_names[class_id],
                'confidence': confidence,
                'bbox': [x_min, y_min, x_max, y_max]
            })

        return detections

    def extract_traffic_light_regions(self, detections, confidence_threshold=0.5):

        print("Extracting traffic light regions...")

        traffic_light_boxes = []

        for detection in detections:
            class_id = detection['class_id']
            confidence = detection['confidence']
            bbox = detection['bbox']

            # Check if the detected object is a traffic light and meets the confidence threshold
            if class_id == self.class_names.index('traffic_light') and confidence >= confidence_threshold:
                traffic_light_boxes.append(bbox)

        return traffic_light_boxes


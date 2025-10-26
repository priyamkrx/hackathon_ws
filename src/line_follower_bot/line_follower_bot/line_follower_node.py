import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from geometry_msgs.msg import Twist
from cv_bridge import CvBridge
import cv2
import numpy as np

class LineFollower(Node):
    """
    A simple line follower node.
    
    This node subscribes to an image topic, processes the image to find a line,
    calculates the error from the center, and publishes a Twist message
    to control a differential drive robot.
    """
    
    def __init__(self):
        super().__init__('line_follower_node')
        
        # === THIS IS THE FIX ===
        # The diff_drive_controller listens on this topic.
        self.publisher_ = self.create_publisher(
            Twist, 
            '/diff_drive_controller/cmd_vel_unstamped', 
            10)
        
        self.subscription_ = self.create_subscription(
            Image, 
            '/camera/image_raw', 
            self.image_callback, 
            10)
        
        self.bridge_ = CvBridge()
        
        # --- TUNING PARAMETERS ---
        
        # Proportional gain (Kp)
        # - Higher: Turns more sharply. Too high causes wiggling.
        # - Lower: Turns more gently. Too low cuts corners.
        self.Kp_ = 0.005 
        
        # Constant forward speed
        self.linear_speed_ = 0.1
        
        # Color thresholds for the black line in HSV space
        # --- HACKATHON: You will need to tune these! ---
        self.lower_black_ = np.array([0, 0, 0])
        self.upper_black_ = np.array([180, 255, 50])
        
        # --- END TUNING ---
        
        self.get_logger().info('Line Follower Node has started. Waiting for images...')

    def image_callback(self, msg):
        """
        This function is called every time a new image is received.
        """
        try:
            # Convert ROS 2 Image message to OpenCV image
            cv_image = self.bridge_.imgmsg_to_cv2(msg, 'bgr8')
        except Exception as e:
            self.get_logger().error(f'Failed to convert image: {e}')
            return

        h, w, d = cv_image.shape

        # 1. CROP: We only care about the bottom half of the image
        crop_img = cv_image[int(h/2):, :]

        # 2. CONVERT: Convert to HSV colorspace
        hsv = cv2.cvtColor(crop_img, cv2.COLOR_BGR2HSV)

        # 3. MASK: Create a binary image (white = line, black = not line)
        mask = cv2.inRange(hsv, self.lower_black_, self.upper_black_)

        # 4. FIND CENTER: Calculate the "center of mass" of the white pixels
        M = cv2.moments(mask)
        
        twist_msg = Twist()

        if M['m00'] > 0:
            # A line was detected
            
            # Calculate the center X-coordinate of the line blob
            cx = int(M['m10'] / M['m00'])
            
            # Find the center of the image frame
            image_center_x = w / 2
            
            # 5. CALCULATE ERROR:
            # Error = difference between where the line IS (cx)
            # and where we WANT it to be (image_center_x)
            error = image_center_x - cx
            
            # 6. CONTROL:
            # Proportional Controller (P-Controller)
            # The turning speed is proportional to the error
            twist_msg.angular.z = self.Kp_ * error
            
            # We always drive forward at a constant speed
            twist_msg.linear.x = self.linear_speed_
            
        else:
            # No line was detected.
            # Stop the robot.
            twist_msg.linear.x = 0.0
            twist_msg.angular.z = 0.0
            self.get_logger().warn('No line detected. Stopping.')

        # 7. PUBLISH: Send the command to the robot
        self.publisher_.publish(twist_msg)
        
        # (Optional) Uncomment these lines to see what the robot sees
        # cv2.imshow("Original", cv_image)
        # cv2.imshow("Line Mask", mask)
        # cv2.waitKey(1)

def main(args=None):
    rclpy.init(args=args)
    line_follower = LineFollower()
    rclpy.spin(line_follower)
    line_follower.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

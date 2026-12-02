#!/usr/bin/env python3
"""Camera-only ROS 2 AutoRace lane detector, based on ROBOTIS detect_lane.py.

Input must already be calibrated / perspective-rectified as in AutoRace Part I.
No external sensors, network models or Raspberry Pi-side processing required.
"""
import cv2
import numpy as np
import rclpy
from cv_bridge import CvBridge
from rclpy.node import Node
from sensor_msgs.msg import Image, CompressedImage
from std_msgs.msg import Float64, UInt8


class DetectLaneRobust(Node):
    def __init__(self):
        super().__init__('detect_lane')  # Keep original node name / remappings
        self.declare_parameter('input_compressed', False)
        self.declare_parameter('output_compressed', True)
        self.declare_parameter('target_width', 1000)
        self.declare_parameter('target_height', 600)
        self.declare_parameter('lane_width_px', 560.0)
        self.declare_parameter('lookahead_fraction', 350.0 / 600.0)
        self.declare_parameter('min_confidence', 0.35)
        self.declare_parameter('min_pixels', 180)
        self.declare_parameter('max_missed_frames', 2)
        self.declare_parameter('clahe_clip_limit', 2.0)
        self.declare_parameter('debug_images', True)
        self.declare_parameter('roi_top_fraction', 0.10)
        self.declare_parameter('smoothing', 0.45)

        # Preserve Part I HSV tuning defaults, add HLS and contrast features.
        original = {
            'detect.lane.white.hue_l': 0,
            'detect.lane.white.hue_h': 179,
            'detect.lane.white.saturation_l': 0,
            'detect.lane.white.saturation_h': 70,
            'detect.lane.white.lightness_l': 105,
            'detect.lane.white.lightness_h': 255,
            'detect.lane.yellow.hue_l': 10,
            'detect.lane.yellow.hue_h': 127,
            'detect.lane.yellow.saturation_l': 70,
            'detect.lane.yellow.saturation_h': 255,
            'detect.lane.yellow.lightness_l': 95,
            'detect.lane.yellow.lightness_h': 255,
            'is_detection_calibration_mode': False,
        }

        for name, default in original.items():
            self.declare_parameter(name, default)

        self.bridge = CvBridge()

        self.width = int(self.get_parameter('target_width').value)
        self.height = int(self.get_parameter('target_height').value)
        self.lane_width = float(self.get_parameter('lane_width_px').value)

        self.y_target = int(np.clip(
            self.height * float(self.get_parameter('lookahead_fraction').value),
            0, self.height - 1))

        self.min_pixels = int(self.get_parameter('min_pixels').value)
        self.min_confidence = float(self.get_parameter('min_confidence').value)
        self.missed_limit = int(self.get_parameter('max_missed_frames').value)
        self.alpha = float(self.get_parameter('smoothing').value)
        self.roi_top = int(
            self.height * float(self.get_parameter('roi_top_fraction').value)
        )

        self.debug = bool(self.get_parameter('debug_images').value)
        self.output_compressed = bool(
            self.get_parameter('output_compressed').value
        )

        self.last_fit = {'left': None, 'right': None}
        self.missed = {'left': 0, 'right': 0}

        self.kernel = cv2.getStructuringElement(
            cv2.MORPH_RECT, (5, 5)
        )

        self.clahe = cv2.createCLAHE(
            clipLimit=float(
                self.get_parameter('clahe_clip_limit').value
            ),
            tileGridSize=(8, 8)
        )

        self.pub_lane = self.create_publisher(
            Float64, '/detect/lane', 1
        )

        self.pub_confidence = self.create_publisher(
            Float64, '/detect/lane_confidence', 1
        )

        self.pub_state = self.create_publisher(
            UInt8, '/detect/lane_state', 1
        )

        self.pub_yellow = self.create_publisher(
            UInt8, '/detect/yellow_line_reliability', 1
        )

        self.pub_white = self.create_publisher(
            UInt8, '/detect/white_line_reliability', 1
        )

        if self.output_compressed:
            self.pub_debug = self.create_publisher(
                CompressedImage,
                '/detect/image_output/compressed',
                1
            )
        else:
            self.pub_debug = self.create_publisher(
                Image,
                '/detect/image_output',
                1
            )

        if bool(self.get_parameter('input_compressed').value):
            self.sub_image = self.create_subscription(
                CompressedImage,
                '/detect/image_input/compressed',
                self.cb_find_lane,
                1
            )
        else:
            self.sub_image = self.create_subscription(
                Image,
                '/detect/image_input',
                self.cb_find_lane,
                1
            )

        self.get_logger().info(
            'Robust lane detector online '
            '(requires perspective-rectified input).'
        )

    def hsv_mask(self, hsv, color):
        p = lambda s: int(
            self.get_parameter(
                f'detect.lane.{color}.{s}'
            ).value
        )

        low = np.array([
            p('hue_l'),
            p('saturation_l'),
            p('lightness_l')
        ], dtype=np.uint8)

        high = np.array([
            p('hue_h'),
            p('saturation_h'),
            p('lightness_h')
        ], dtype=np.uint8)

        return cv2.inRange(hsv, low, high)

    def preprocess(self, image):
        # CLAHE: Improve local contrast
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)

        lab[:, :, 0] = self.clahe.apply(
            lab[:, :, 0]
        )

        improved = cv2.cvtColor(
            lab, cv2.COLOR_LAB2BGR
        )

        # Gaussian blur: Reduce image noise
        improved = cv2.GaussianBlur(
            improved, (5, 5), 0
        )

        # Convert image into different color spaces
        hsv = cv2.cvtColor(
            improved, cv2.COLOR_BGR2HSV
        )

        hls = cv2.cvtColor(
            improved, cv2.COLOR_BGR2HLS
        )

        gray = cv2.cvtColor(
            improved, cv2.COLOR_BGR2GRAY
        )

        # Canny edge detection
        edges = cv2.Canny(
            gray, 55, 135
        )

        edge_support = cv2.dilate(
            edges,
            np.ones((3, 3), np.uint8),
            iterations=1
        )

        # HSV lane detection
        yhsv = self.hsv_mask(hsv, 'yellow')
        whsv = self.hsv_mask(hsv, 'white')

        # Additional HLS filtering
        yellow_hls = cv2.inRange(
            hls,
            (12, 45, 75),
            (48, 245, 255)
        )

        # Adaptive brightness threshold for white lane
        local_bright = int(
            np.clip(
                np.percentile(hls[:, :, 1], 82),
                120,
                220
            )
        )

        white_hls = cv2.inRange(
            hls,
            (0, local_bright, 0),
            (179, 255, 105)
        )

        # Combine HSV and HLS masks
        yellow = cv2.bitwise_or(
            yhsv, yellow_hls
        )

        white = cv2.bitwise_or(
            whsv, white_hls
        )

        # Prevent yellow lane from being classified as white
        white = cv2.bitwise_and(
            white,
            cv2.bitwise_not(yellow)
        )

        # Edge-assisted lane detection
        yellow = cv2.bitwise_or(
            yellow,
            cv2.bitwise_and(
                cv2.dilate(
                    yellow,
                    np.ones((5, 5), np.uint8)
                ),
                edge_support
            )
        )

        white = cv2.bitwise_or(
            white,
            cv2.bitwise_and(
                cv2.dilate(
                    white,
                    np.ones((5, 5), np.uint8)
                ),
                edge_support
            )
        )

        # Morphological operations
        for mask in (yellow, white):
            mask[:self.roi_top, :] = 0

            mask[:] = cv2.morphologyEx(
                mask,
                cv2.MORPH_OPEN,
                self.kernel
            )

            mask[:] = cv2.morphologyEx(
                mask,
                cv2.MORPH_CLOSE,
                self.kernel
            )

        return yellow, white

    def fit_line(self, mask, side):
        """
        Polynomial fitting with previous-frame tracking.
        Falls back to sliding-window detection.
        """

        h, w = mask.shape
        ys, xs = np.nonzero(mask)

        prior = self.last_fit[side]

        if (
            prior is not None
            and self.missed[side] <= self.missed_limit
        ):
            expected = np.polyval(
                prior, ys
            )

            keep = np.abs(
                xs - expected
            ) < max(32, int(w * 0.075))

            px = xs[keep]
            py = ys[keep]

        else:
            px = np.array([], dtype=int)
            py = np.array([], dtype=int)

        # Sliding-window fallback
        if len(px) < self.min_pixels:
            histogram = np.count_nonzero(
                mask[h // 2:, :],
                axis=0
            )

            midpoint = w // 2

            if side == 'left':
                sl = slice(0, midpoint)
            else:
                sl = slice(midpoint, w)

            histogram_side = histogram[sl]

            if (
                histogram_side.size == 0
                or histogram_side.max() < 4
            ):
                return None, 0.0

            peak = int(
                np.argmax(histogram_side)
            )

            if side == 'right':
                peak += midpoint

            current = peak
            choices = []

            margin = max(
                25, int(w * 0.07)
            )

            for win in range(12):
                upper = h - win * h // 12
                lower = h - (win + 1) * h // 12

                in_win = np.where(
                    (ys >= lower)
                    & (ys < upper)
                    & (np.abs(xs - current) < margin)
                )[0]

                if len(in_win) > 12:
                    current = int(
                        np.median(xs[in_win])
                    )

                    choices.append(in_win)

            if not choices:
                return None, 0.0

            chosen = np.concatenate(choices)

            px = xs[chosen]
            py = ys[chosen]

        if (
            len(px) < self.min_pixels
            or len(np.unique(py)) < 25
        ):
            return None, 0.0

        try:
            fit = np.polyfit(
                py.astype(np.float64),
                px.astype(np.float64),
                2
            )

        except (ValueError, np.linalg.LinAlgError):
            return None, 0.0

        samples_y = np.linspace(
            int(h * 0.3),
            h - 1,
            9
        )

        sampled_x = np.polyval(
            fit, samples_y
        )

        if (
            not np.all(np.isfinite(sampled_x))
            or np.any(sampled_x < -0.12 * w)
            or np.any(sampled_x > 1.12 * w)
        ):
            return None, 0.0

        # Detection confidence
        residual = float(
            np.median(
                np.abs(
                    px - np.polyval(fit, py)
                )
            )
        )

        coverage = float(
            np.ptp(py)
        ) / h

        quality = np.clip(
            len(px) / max(500.0, h * 2.0),
            0,
            1
        )

        confidence = float(
            np.clip(
                coverage
                * quality
                * np.exp(-residual / 32.0),
                0,
                1
            )
        )

        return fit, confidence

    def cb_find_lane(self, msg):
        try:
            # Convert ROS2 image message to OpenCV image
            if isinstance(msg, CompressedImage):
                image = cv2.imdecode(
                    np.frombuffer(
                        msg.data,
                        np.uint8
                    ),
                    cv2.IMREAD_COLOR
                )
            else:
                image = self.bridge.imgmsg_to_cv2(
                    msg,
                    desired_encoding='bgr8'
                )

            if image is None:
                raise ValueError(
                    'Empty camera image'
                )

            if image.shape[:2] != (
                self.height,
                self.width
            ):
                image = cv2.resize(
                    image,
                    (self.width, self.height),
                    interpolation=cv2.INTER_AREA
                )

            # Advanced image preprocessing
            ym, wm = self.preprocess(image)

            raw = {}
            conf = {}

            # Detect left and right lane boundaries
            for side, mask in [
                ('left', ym),
                ('right', wm)
            ]:
                fit, quality = self.fit_line(
                    mask, side
                )

                if (
                    fit is not None
                    and quality >= 0.18
                ):
                    # Temporal smoothing
                    if self.last_fit[side] is not None:
                        fit = (
                            self.alpha * fit
                            + (1 - self.alpha)
                            * self.last_fit[side]
                        )

                    self.last_fit[side] = fit
                    self.missed[side] = 0

                    raw[side] = fit
                    conf[side] = quality

                else:
                    self.missed[side] += 1

                    raw[side] = None
                    conf[side] = 0.0

                    if (
                        self.missed[side]
                        > self.missed_limit
                    ):
                        self.last_fit[side] = None

            left = raw['left']
            right = raw['right']

            valid_left = left is not None
            valid_right = right is not None

            # Validate lane width
            if valid_left and valid_right:
                y_values = np.array([
                    self.y_target,
                    int(self.height * 0.80),
                    self.height - 1
                ])

                widths = (
                    np.polyval(right, y_values)
                    - np.polyval(left, y_values)
                )

                if (
                    np.any(widths <= 0)
                    or np.any(
                        widths < self.lane_width * 0.55
                    )
                    or np.any(
                        widths > self.lane_width * 1.5
                    )
                ):
                    if conf['left'] >= conf['right']:
                        right = None
                        valid_right = False
                        conf['right'] = 0.0

                    else:
                        left = None
                        valid_left = False
                        conf['left'] = 0.0

                else:
                    self.lane_width = float(
                        np.clip(
                            0.97 * self.lane_width
                            + 0.03 * np.median(widths),
                            self.width * 0.25,
                            self.width * 0.75
                        )
                    )

            # Calculate lane center
            if valid_left and valid_right:
                center = (
                    np.polyval(left, self.y_target)
                    + np.polyval(right, self.y_target)
                ) / 2

                confidence = min(
                    1.0,
                    0.3 + 0.7 * min(
                        conf['left'],
                        conf['right']
                    )
                )

                state = 2

            elif valid_left:
                center = (
                    np.polyval(left, self.y_target)
                    + self.lane_width / 2
                )

                confidence = (
                    0.6 * conf['left']
                )

                state = 1

            elif valid_right:
                center = (
                    np.polyval(right, self.y_target)
                    - self.lane_width / 2
                )

                confidence = (
                    0.6 * conf['right']
                )

                state = 3

            else:
                center = None
                confidence = 0.0
                state = 0

            # Validate lane center
            if (
                center is None
                or not np.isfinite(center)
                or not (0 <= center <= self.width)
            ):
                center = None
                confidence = 0.0
                state = 0

            if confidence < self.min_confidence:
                center = None
                state = 0

            # Publish lane confidence
            self.pub_confidence.publish(
                Float64(data=float(confidence))
            )

            # Publish lane state
            self.pub_state.publish(
                UInt8(data=state)
            )

            # Publish lane reliability
            self.pub_yellow.publish(
                UInt8(
                    data=int(
                        np.clip(
                            conf['left'] * 100,
                            0,
                            100
                        )
                    )
                )
            )

            self.pub_white.publish(
                UInt8(
                    data=int(
                        np.clip(
                            conf['right'] * 100,
                            0,
                            100
                        )
                    )
                )
            )

            # Publish detected lane center
            if center is not None:
                self.pub_lane.publish(
                    Float64(data=float(center))
                )

            # Visualization
            if (
                self.debug
                and self.pub_debug.get_subscription_count() > 0
            ):
                out = image.copy()

                ys = np.arange(
                    self.roi_top,
                    self.height
                )

                for fit, color in (
                    (left, (0, 255, 255)),
                    (right, (255, 255, 255))
                ):
                    if fit is not None:
                        xs = np.clip(
                            np.polyval(fit, ys),
                            0,
                            self.width - 1
                        ).astype(np.int32)

                        points = np.column_stack(
                            (xs, ys)
                        ).reshape(-1, 1, 2)

                        cv2.polylines(
                            out,
                            [points],
                            False,
                            color,
                            5
                        )

                if center is not None:
                    cv2.circle(
                        out,
                        (
                            int(center),
                            self.y_target
                        ),
                        12,
                        (0, 0, 255),
                        -1
                    )

                cv2.putText(
                    out,
                    f'confidence={confidence:.2f} '
                    f'state={state}',
                    (12, 32),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 0),
                    2
                )

                if self.output_compressed:
                    self.pub_debug.publish(
                        self.bridge.cv2_to_compressed_imgmsg(
                            out,
                            dst_format='jpg'
                        )
                    )

                else:
                    self.pub_debug.publish(
                        self.bridge.cv2_to_imgmsg(
                            out,
                            encoding='bgr8'
                        )
                    )

        except Exception as exc:
            self.get_logger().error(
                f'Lane detector frame failed: {exc}'
            )

            self.pub_confidence.publish(
                Float64(data=0.0)
            )

            self.pub_state.publish(
                UInt8(data=0)
            )


def main(args=None):
    rclpy.init(args=args)

    node = DetectLaneRobust()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

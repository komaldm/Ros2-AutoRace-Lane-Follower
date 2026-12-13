<h1 align="center">🏎️ TurtleBot3 AutoRace</h1>
<h2 align="center">Part I — Autonomous Lane Following with ROS2 Humble</h2>
<h3 align="center">Classical Computer Vision • Feedback Control • Real-World Deployment</h3>

<p align="center">
  <img src="https://img.shields.io/badge/ROS2-Humble-22314E?style=for-the-badge&logo=ros&logoColor=white" alt="ROS2 Humble">
  <img src="https://img.shields.io/badge/Ubuntu-Linux-E95420?style=for-the-badge&logo=ubuntu&logoColor=white" alt="Ubuntu">
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/OpenCV-Computer_Vision-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white" alt="OpenCV">
  <img src="https://img.shields.io/badge/Robot-TurtleBot3_Burger-00AEEF?style=for-the-badge" alt="TurtleBot3 Burger">
</p>

<p align="center"><b>A camera-based autonomous lane-following system developed and deployed on a physical TurtleBot3 Burger using ROS2 Humble.</b></p>

<p align="center">
  <a href="#project-overview">Overview</a> •
  <a href="#system-architecture">Architecture</a> •
  <a href="#methodology">Methodology</a> •
  <a href="#control-strategy">Control</a> •
  <a href="#results-and-evaluation">Results</a> •
  <a href="#demonstration-videos">Demo</a> •
  <a href="#installation">Installation</a> •
  <a href="#running-the-system">Run</a>
</p>

---

## Project Overview

This repository presents **Part I of the TurtleBot3 AutoRace project**, focusing on autonomous lane following using classical computer vision and feedback control. The system processes onboard camera images to detect yellow and white lane boundaries, estimate the lane center, and generate motion commands for a physical TurtleBot3 Burger.

The implementation builds on the [ROBOTIS TurtleBot3 AutoRace framework](https://docs.robotis.com/docs/systems/turtlebot3/autonomous_driving/) and is adapted for **ROS2 Humble**.

<!-- IMAGE 01 — Drag and drop a photograph of the physical TurtleBot3 and AutoRace track on the blank line below. -->



*Physical TurtleBot3 Burger and experimental AutoRace track.*

### Project objectives

- Detect yellow and white lane boundaries in real time using camera-only perception.
- Estimate lane geometry and lane-center deviation.
- Generate stable feedback-based steering commands.
- Improve robustness against imperfect lane observations.
- Deploy and evaluate the complete perception-to-control pipeline on a physical robot.

> **Part II:** The learning-based extension explores self-supervised lane perception with DINOv2. See [Part II — Self-Supervised Lane Following](https://github.com/komaldm/Self-Supervised-based-lane-follower-using-Dinov2-Model).

---

## Key Features

| Feature | Description |
|:---|:---|
| Camera-based perception | Onboard Raspberry Pi OV5647 camera |
| Image preprocessing | Image compensation and perspective projection |
| Lane boundary detection | Classical detection of yellow and white markings |
| Lane geometry | Estimation of the lane center from detected boundaries |
| Feedback control | Steering from lane-center error; robust and adaptive controller variants |
| Physical deployment | Distributed ROS2 communication between the robot and a remote PC |

---

## System Architecture

The system follows a modular ROS2 perception-to-control architecture. Camera observations are processed on the remote PC, and velocity commands are sent back to the robot over Wi-Fi.

```mermaid
flowchart LR
    A["Camera<br/>OV5647 · ROS2"] --> B["Preprocessing<br/>Compensation · Projection"]
    B --> C["Lane Perception<br/>Boundary Detection · Lane Center"]
    C --> D["Motion Control<br/>Linear · Angular Velocity"]
    D --> E["TurtleBot3<br/>Burger"]
    E -. Robot motion .-> A
    classDef sensing fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef perception fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef motion fill:#fce7f3,stroke:#db2777,color:#111827
    classDef robot fill:#e0e7ff,stroke:#4f46e5,color:#111827
    class A sensing
    class B,C perception
    class D motion
    class E robot
```

### Hardware and software

| Component | Specification / purpose |
|:---|:---|
| Mobile robot | TurtleBot3 Burger |
| Onboard computer | Raspberry Pi |
| Camera | Raspberry Pi Camera Module OV5647 |
| Processing computer | Remote Ubuntu PC |
| Communication | Wi-Fi / ROS2 |
| ROS distribution | Humble Hawksbill |
| Programming language | Python |
| Computer vision | OpenCV |
| Numerical processing | NumPy |
| Camera interface | `camera_ros` |
| Build system | `colcon` |

### Distributed deployment

```mermaid
flowchart LR
    A["TurtleBot3 Burger<br/>Raspberry Pi · Camera · Motors"] -->|Camera images| B["Remote Ubuntu PC<br/>Perception · Lane geometry · Control"]
    B -->|Velocity commands| A
    classDef robot fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef pc fill:#dcfce7,stroke:#16a34a,color:#111827
    class A robot
    class B pc
```

---

## Repository Structure

The main components follow the ROS2 package structure used by TurtleBot3 AutoRace. The tree below shows the core baseline files.

```text
turtlebot3_ws/
└── src/
    └── turtlebot3_autorace/
        ├── turtlebot3_autorace_camera/
        │   └── turtlebot3_autorace_camera/
        │       ├── image_compensation.py
        │       └── image_projection.py
        ├── turtlebot3_autorace_detect/
        │   └── turtlebot3_autorace_detect/
        │       └── detect_lane.py
        └── turtlebot3_autorace_mission/
            ├── turtlebot3_autorace_mission/
            │   └── control_lane.py
            └── launch/
                └── control_lane.launch.py
```

| File | Responsibility |
|:---|:---|
| `image_compensation.py` | Camera image preprocessing |
| `image_projection.py` | Perspective transformation |
| `detect_lane.py` | Baseline lane detection |
| `detect_lane_robust.py` | Improved lane detection |
| `control_lane.py` | Baseline lane-following control |
| `control_lane_robust.py` | Robust lane-following control |
| `control_lane_adaptive.py` | Adaptive velocity and steering control |
| `control_lane_adaptive.launch.py` | Adaptive controller launch configuration |

---

## Methodology

### 1. Camera calibration

Intrinsic and extrinsic camera calibration are used to improve geometric accuracy before lane detection and perspective projection. The experimental calibration setup uses an **11 × 7 checkerboard**.

<!-- IMAGE 02 — Drag and drop the checkerboard / camera calibration setup photograph below. -->

<p align="center">
  <img width="500" alt="Camera Calibration" src="https://github.com/user-attachments/assets/e07e2475-c321-4497-a256-4225718475f3" />
</p>

<p align="center">
  <em>Checkerboard-based camera calibration setup.</em>
</p>

### 2. Image compensation

Camera images are preprocessed to improve the consistency of lane-boundary detection.

| Component | Detail |
|:---|:---|
| Main file | `image_compensation.py` |

<p align="center">
  <img width="900" alt="Raw and Compressed Camera Images" src="https://github.com/user-attachments/assets/e7ad52ab-37dc-4fc0-8eaa-9d6b8f4e4274" />
</p>

<p align="center">
  <em>Comparison and Rectified image.</em>
</p>


### 3. Perspective projection

A perspective transformation converts the camera view into a projected representation suitable for lane analysis.

| Component | Detail |
|:---|:---|
| Main file | `image_projection.py` |
| Output topic | `/camera/image_projected` |


<p align="center">
  <img width="900" alt="Raw and Compressed Camera Images" src="https://github.com/user-attachments/assets/aa059c9b-bdfd-4895-b788-ee7ee139532b" />
</p>

<p align="center">
  <em>Extrincis calibration and Projected image </em>
</p>


### 4. Lane boundary detection

The detector extracts the yellow and white road markings from the processed image. These boundaries provide the geometric information needed to estimate the lane center.

| Component | Detail |
|:---|:---|
| Baseline detector | `detect_lane.py` |
| Improved detector | `detect_lane_robust.py` |
| Lane output topic | `/detect/lane` |


<p align="center">
  <img width="900" alt="Raw and Compressed Camera Images" src="https://github.com/user-attachments/assets/0cbb4424-0cd4-458c-97c0-9ef4e512c760" />
</p>

<p align="center">
  <em>Detected lane boundaries and lane estimation. </em>
</p>

---

## Control Strategy

The lane-following controller uses the estimated lane center to generate steering commands. The following equations describe the basic feedback-control principle; individual controller variants may include additional logic and safety constraints.

### 1. Lane-center tracking error

The horizontal error between the estimated lane center and the desired image reference is defined as

```math
e(t) = x_{\mathrm{lane}}(t) - x_{\mathrm{ref}}(t)
```

where:

| Symbol | Definition |
|:---|:---|
| $`x_{\mathrm{lane}}(t)`$ | Estimated lane-center position |
| $`x_{\mathrm{ref}}(t)`$ | Desired image reference position |
| $`e(t)`$ | Horizontal lane-center tracking error |


<p align="center">
  <img width="700" alt="Raw and Compressed Camera Images" src="https://github.com/user-attachments/assets/6e7b25ec-3cc0-4b95-b012-5910e30bb505" />
</p>

<p align="center">
  <em>Geometric illustration of the lane center, image reference and tracking error. </em>
</p>

### 2. Proportional–derivative steering

A basic proportional–derivative (PD) feedback law generates the angular velocity command:

```math
\omega(t) = -K_p e(t) - K_d \frac{\mathrm{d}e(t)}{\mathrm{d}t}
```

| Symbol | Definition |
|:---|:---|
| $`\omega(t)`$ | Commanded angular velocity |
| $`K_p`$ | Proportional gain |
| $`K_d`$ | Derivative gain |
| $`\frac{\mathrm{d}e(t)}{\mathrm{d}t}`$ | Rate of change of the tracking error |

The proportional term corrects the current deviation, while the derivative term responds to changes in the error. The steering sign convention depends on the image coordinate system and controller implementation.

### 3. Controller variants

| Controller | Purpose |
|:---|:---|
| Baseline | Basic feedback-based lane following |
| Robust | Improved lane-following control |
| Adaptive | Adaptive linear velocity and steering control |

The controllers generate linear and angular velocity commands for the TurtleBot3. Additional lane geometry and safety constraints may be used depending on the controller variant.

---

## Results and Evaluation

The system is evaluated through physical TurtleBot3 AutoRace experiments. The evaluation focuses on the complete perception-to-control pipeline.

| Evaluation criterion | Description |
|:---|:---|
| Autonomous lane following | Ability to navigate the track without manual steering |
| Lane-center tracking | Deviation from the desired lane center |
| Straight and curved sections | Ability to follow the track geometry |
| Perception stability | Consistency of detected lane boundaries during motion |

The original project documentation does not report numerical tracking metrics or a quantitative comparison between controller variants.

---

## Demonstration Videos

### Demo 1 — Complete autonomous lap

Real-world demonstration of the complete camera-based perception and feedback-control pipeline on a physical TurtleBot3 Burger.

https://github.com/user-attachments/assets/8686895a-1578-4bff-b06c-69ece5fe71d2

<!-- OPTIONAL VIDEO — Drag and drop any additional demonstration video below, outside the comment. -->



---

## Installation

### 1. Prerequisites

- Ubuntu with [ROS2 Humble](https://docs.ros.org/en/humble/Installation.html) installed.
- A configured [TurtleBot3 Burger](https://emanual.robotis.com/docs/en/platform/turtlebot3/overview/) and Raspberry Pi camera support.
- Network connectivity between the robot and remote PC.
- ROS2 TurtleBot3 packages.

### 2. Create and clone the workspace

On the remote Ubuntu PC:

```bash
mkdir -p ~/turtlebot3_ws/src
cd ~/turtlebot3_ws/src
git clone https://github.com/komaldm/Ros2-AutoRace-Lane-Follower.git
```

### 3. Install dependencies

```bash
source /opt/ros/humble/setup.bash
cd ~/turtlebot3_ws
rosdep install --from-paths src --ignore-src -r -y
```

If OpenCV or NumPy is not already installed:

```bash
sudo apt update
sudo apt install python3-opencv python3-numpy
```

### 4. Build and source the workspace

```bash
cd ~/turtlebot3_ws
colcon build --symlink-install
source install/setup.bash
```

Optionally, source the workspace automatically in new terminals:

```bash
echo 'source ~/turtlebot3_ws/install/setup.bash' >> ~/.bashrc
```

---

## Running the System

Use separate terminals for the robot bringup, camera, perception and controller. Source the ROS2 environment and the relevant workspace in each terminal before launching nodes.

### 1. Connect to the robot and launch bringup

From the remote Ubuntu PC:

```bash
ssh ubuntu@192.168.0.200
```

Replace the example IP address with the current IP address of your TurtleBot3. On the robot:

```bash
export TURTLEBOT3_MODEL=burger
ros2 launch turtlebot3_bringup robot.launch.py
```

### 2. Start the camera

In a separate terminal on the machine connected to the physical camera (normally the robot's Raspberry Pi):

```bash
ros2 run camera_ros camera_node --ros-args -p format:=RGB888
```

### 3. Verify the camera topics

On the remote Ubuntu PC:

```bash
ros2 topic list | grep camera
ros2 topic hz /camera/image_raw
```

For compressed images:

```bash
ros2 topic hz /camera/image_raw/compressed
```

### 4. Camera calibration

Verify the calibration for a new camera installation before performing lane detection.

**Intrinsic calibration**

```bash
ros2 launch turtlebot3_autorace_camera intrinsic_camera_calibration.launch.py
```

**Extrinsic calibration**

```bash
ros2 launch turtlebot3_autorace_camera extrinsic_camera_calibration.launch.py calibration_mode:=True
```

### 5. Lane detection

Before starting the lane detector, ensure that camera images are being published, image compensation and projection are running, and the workspace is sourced.

<!-- Add the exact image compensation, projection and lane detection launch commands here. They are not specified in the original README. -->

Verify the lane output and publishing frequency:

```bash
ros2 topic echo /detect/lane
```

```bash
ros2 topic hz /detect/lane
```

### 6. Start the baseline lane controller

After verifying valid lane observations and ensuring the track is clear, run:

```bash
ros2 run turtlebot3_autorace_mission control_lane
```

---

## Limitations and Future Work

- Improve lane detection under challenging lighting conditions.
- Reduce image-processing latency.
- Develop curvature-aware velocity planning and improve sharp-turn anticipation.
- Perform systematic controller parameter optimization.
- Quantify tracking accuracy and compare controller variants.
- Compare classical perception with learning-based alternatives.

### Part II — Self-Supervised Visual Perception

Part II investigates self-supervised visual representation learning using DINOv2 as an alternative to classical lane detection and manually labeled training datasets.

**[Explore Part II — Self-Supervised Lane Following with DINOv2](https://github.com/komaldm/Self-Supervised-based-lane-follower-using-Dinov2-Model)**

---

## References

1. [ROBOTIS — TurtleBot3 AutoRace](https://emanual.robotis.com/docs/en/platform/turtlebot3/autonomous_driving/)
2. [ROBOTIS — TurtleBot3 Documentation](https://emanual.robotis.com/docs/en/platform/turtlebot3/overview/)
3. [ROS2 Humble Documentation](https://docs.ros.org/en/humble/)
4. [OpenCV Documentation](https://docs.opencv.org/4.x/)
5. [ROS2 Quality of Service](https://docs.ros.org/en/humble/Concepts/Intermediate/About-Quality-of-Service-Settings.html)

## Acknowledgments

This project builds on the ROBOTIS TurtleBot3 AutoRace framework and the open-source ROS2 robotics ecosystem. The implementation has been adapted and extended for autonomous lane-following experiments on a physical TurtleBot3 Burger.

---

<p align="center"><b>🏎️ TurtleBot3 AutoRace — Part I</b></p>
<p align="center"><i>From camera perception to autonomous robot navigation.</i></p>

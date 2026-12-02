<div align="center">

# 🏎️ TurtleBot3 AutoRace
## Part I — Autonomous Lane Following with ROS2 Humble

### Camera-Based Lane Detection • Adaptive Motion Control • Real-Time Robotics

![ROS2](https://img.shields.io/badge/ROS2-Humble-22314E?style=for-the-badge&logo=ros&logoColor=white)
![Ubuntu](https://img.shields.io/badge/Ubuntu-Linux-E95420?style=for-the-badge&logo=ubuntu&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer_Vision-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
![Robot](https://img.shields.io/badge/Robot-TurtleBot3_Burger-00AEEF?style=for-the-badge)

**A camera-based autonomous lane-following system developed and
deployed on a physical TurtleBot3 Burger using ROS2 Humble.**

[Overview](#-project-overview) •
[Architecture](#-system-architecture) •
[Installation](#-installation) •
[Run](#-running-the-system) •
[Results](#-results-and-evaluation) •
[Videos](#-demonstration-videos)

</div>

---

## 📌 Project Overview

This repository presents **Part I of the TurtleBot3 AutoRace
project**, focusing on autonomous lane following using classical
computer vision and feedback control.

The system processes real-time camera images to detect road
boundaries, estimate the lane center, and generate motion commands
that enable a TurtleBot3 Burger to navigate the AutoRace track.

The implementation is based on the ROBOTIS TurtleBot3 AutoRace
framework followed the documentation https://docs.robotis.com/docs/systems/turtlebot3/autonomous_driving/ and adapted for **ROS2 Humble**.

### 🎯 Project Objectives

- Develop autonomous lane following using camera-only perception.
- Detect yellow and white lane boundaries in real time.
- Estimate lane geometry and center position.
- Implement feedback-based steering control.
- Improve robustness against imperfect lane observations.
- Develop adaptive velocity control for straight and curved sections.
- Minimize lane-center deviation while maintaining stable navigation.
- Deploy and test the complete pipeline on a physical TurtleBot3 Burger.

> **Project Scope:** This repository covers Part I, which uses
> classical computer vision. Self-supervised deep learning is
> explored separately in Part II.

---

## ✨ Key Features

| Feature | Description |
|:---|:---|
| 📷 Camera-Based Perception | Lane detection using an onboard Raspberry Pi camera |
| 🟡 Lane Boundary Detection | Detection of yellow and white road markings |
| 🔄 Image Preprocessing | Compensation and perspective transformation |
| 🎯 Lane Center Estimation | Geometric estimation of the lane center |
| 🧭 Feedback Steering | Angular velocity control based on lane geometry |
| ⚡ Adaptive Speed | Configurable velocity limits for different driving conditions |
| 🛡️ Safety Monitoring | Validation of lane observations and stopping on invalid data |
| 🤖 Physical Deployment | ROS2-based operation on a TurtleBot3 Burger |

---

## 🏗️ System Architecture

The system follows a modular ROS2 architecture.

```mermaid
flowchart TD
    A["📷 Raspberry Pi Camera<br/>OV5647"] --> B["Camera ROS2 Node"]

    B --> C["Image Compensation"]
    C --> D["Perspective Projection"]

    D --> E["Lane Detection<br/>Yellow + White Boundaries"]

    E --> F["Lane Geometry Estimation"]

    F --> G["Lane Controller"]

    G --> H["Velocity Commands<br/>Linear + Angular"]

    H --> I["TurtleBot3 Burger"]

    I -. "Robot Motion" .-> A

    style A fill:#dbeafe,stroke:#2563eb,color:#111827
    style B fill:#dbeafe,stroke:#2563eb,color:#111827
    style C fill:#dcfce7,stroke:#16a34a,color:#111827
    style D fill:#dcfce7,stroke:#16a34a,color:#111827
    style E fill:#fef9c3,stroke:#ca8a04,color:#111827
    style F fill:#fef9c3,stroke:#ca8a04,color:#111827
    style G fill:#fce7f3,stroke:#db2777,color:#111827
    style H fill:#fce7f3,stroke:#db2777,color:#111827
    style I fill:#e0e7ff,stroke:#4f46e5,color:#111827
```


## 🛠️ Hardware and Software

### Hardware

| Component | Specification |
|:---|:---|
| Mobile Robot | TurtleBot3 Burger |
| Onboard Computer | Raspberry Pi |
| Camera | Raspberry Pi Camera Module OV5647 |
| Communication | Wi-Fi |
| Processing Computer | Remote Ubuntu PC |
| Robot Interface | ROS2 |

### Software

| Software | Version / Purpose |
|:---|:---|
| Ubuntu | Linux operating system |
| ROS2 | Humble Hawksbill |
| Python | ROS2 nodes and control |
| OpenCV | Image processing |
| NumPy | Numerical operations |
| camera_ros | Raspberry Pi camera interface |
| colcon | ROS2 workspace build system |

### Deployment Configuration

The system uses distributed computation.

```text
           TURTLEBOT3 BURGER
          ┌─────────────────┐
          │ Raspberry Pi    │
          │                 │
          │ OV5647 Camera   │
          │                 │
          │ Motor Driver    │
          └────────┬────────┘
                   │
                   │ Wi-Fi / ROS2
                   │
          ┌────────▼────────┐
          │ Remote Ubuntu PC│
          │                 │
          │ Image Processing│
          │ Lane Detection  │
          │ Lane Controller │
          └─────────────────┘
```

Camera images are transmitted to the remote computer,
where perception and lane-following control are performed.

Velocity commands are then sent back to the TurtleBot3.

---

## 📂 Project Structure

The main project components follow the ROS2 package structure
used by TurtleBot3 AutoRace.

```text
turtlebot3_ws/
│
└── src/
    │
    └── turtlebot3_autorace/
        │
        ├── turtlebot3_autorace_camera/
        │   │
        │   └── turtlebot3_autorace_camera/
        │       ├── image_compensation.py
        │       └── image_projection.py
        │
        ├── turtlebot3_autorace_detect/
        │   │
        │   └── turtlebot3_autorace_detect/
        │       ├── detect_lane.py
        │
        └── turtlebot3_autorace_mission/
            │
            ├── turtlebot3_autorace_mission/
            │   ├── control_lane.py
            │
            └── launch/
                └── control_lane.launch.py
```

### Main Components

| File | Responsibility |
|:---|:---|
| `image_compensation.py` | Preprocesses camera images |
| `image_projection.py` | Performs perspective transformation |
| `detect_lane.py` | Baseline lane detection |
| `detect_lane_robust.py` | Improved lane detection |
| `control_lane.py` | Baseline lane-following control |
| `control_lane_robust.py` | Robust lane-following control |
| `control_lane_adaptive.py` | Adaptive velocity and steering control |
| `control_lane_adaptive.launch.py` | Launches the adaptive controller |

---

## 🚀 Installation

### 1. Prerequisites

The following components are required:

- Ubuntu with ROS2 Humble installed.
- A configured TurtleBot3 Burger.
- Raspberry Pi camera support.
- Network connectivity between the robot and remote PC.
- ROS2 TurtleBot3 packages.

ROS2 Humble installation instructions:

https://docs.ros.org/en/humble/Installation.html

TurtleBot3 documentation:

https://emanual.robotis.com/docs/en/platform/turtlebot3/overview/

### 2. Create the ROS2 Workspace

On the remote Ubuntu computer:

```bash
mkdir -p ~/turtlebot3_ws/src
cd ~/turtlebot3_ws/src
```

Clone this repository:

```bash
git clone <YOUR_REPOSITORY_URL>
```

> Replace `<YOUR_REPOSITORY_URL>` with the actual GitHub
> repository URL.

### 3. Install Dependencies

Source ROS2:

```bash
source /opt/ros/humble/setup.bash
```

Install the available ROS2 package dependencies:

```bash
cd ~/turtlebot3_ws

rosdep install \
  --from-paths src \
  --ignore-src \
  -r -y
```

If OpenCV or NumPy is not already installed:

```bash
sudo apt update

sudo apt install \
  python3-opencv \
  python3-numpy
```

### 4. Build the Workspace

```bash
cd ~/turtlebot3_ws

colcon build --symlink-install
```

Source the workspace:

```bash
source ~/turtlebot3_ws/install/setup.bash
```

Optionally add the workspace setup to `.bashrc`:

```bash
echo "source ~/turtlebot3_ws/install/setup.bash" >> ~/.bashrc
```

---

## 📷 Camera Setup

The project uses the Raspberry Pi OV5647 camera.

Camera initialization is performed on the TurtleBot3
Raspberry Pi.

### 1. Connect to TurtleBot3

From the remote Ubuntu PC (Terminal 1):

```bash
ssh ubuntu@192.168.0.200
```

> The address above is an example from a development setup.
> Replace it with the current IP address of your TurtleBot3.
>
### 2. Launch the Turtebot3 burger with bringup. 

On Terminal 1 run:
```bash
export TURTLEBOT3_MODEL=burger
ros2 launch turtlebot3_bringup robot.launch.py
```


### 2. Start the Camera

On Terminal 3 from the remote Ubuntu PC: 

```bash
ros2 run camera_ros camera_node \
  --ros-args \
  -p format:=RGB888
```

### 3. Verify Camera Topics

On the remote Ubuntu PC:

```bash
ros2 topic list | grep camera
```

Check the image stream:

```bash
ros2 topic hz /camera/image_raw
```

For compressed images:

```bash
ros2 topic hz /camera/image_raw/compressed
```

### 4. Camera Calibration

Camera calibration is important for geometric accuracy,
particularly when perspective transformation is used.

The project includes intrinsic and extrinsic camera
calibration procedures.

For a new camera installation, camera calibration should
be verified before performing lane detection.

For Intrinsic calibration:
```bash
$ ros2 launch turtlebot3_autorace_camera intrinsic_camera_calibration.launch.py
```
For Extrinsic calibration:
```bash
ros2 launch turtlebot3_autorace_camera extrinsic_camera_calibration.launch.py calibration_mode:=True

-------


**Camera Calibration Setup**
## Calibration Setup

Before the implementation of this project we did camera calibration using checkerboard of size 11x7.

## 🖼️ Image Processing

### Stage 1 — Image Compensation

The camera images are preprocessed to improve the
consistency of lane-boundary detection.

**Main file:**

```text
image_compensation.py
```

**Image topic:**

```text
/camera/image_compensated
```

### Stage 2 — Perspective Projection

Perspective transformation converts the camera view
into a projected representation suitable for lane analysis.

**Main file:**

```text
image_projection.py
```

**Image topic:**

```text
/camera/image_projected
```

### Stage 3 — Lane Detection

Lane boundaries are extracted from the processed image.

The detector identifies the yellow and white markings
and estimates lane geometry.

**Main files:**

```text
detect_lane.py
```

**Lane geometry topic:**

```text
/detect/lane
```

### Processing Visualization

<table>
<tr>
<td align="center" width="50%">

**1. Raw Camera Image**

<img src="assets/images/raw_camera.png" width="100%" alt="Raw camera image">

</td>
<td align="center" width="50%">

**2. Compensated Image**

<img src="assets/images/compensated.png" width="100%" alt="Compensated image">

</td>
</tr>

<tr>
<td align="center">

**3. Perspective Projection**

<img src="assets/images/projected.png" width="100%" alt="Projected camera image">

</td>
<td align="center">

**4. Lane Detection**

<img src="assets/images/lane_detection.png" width="100%" alt="Detected lane boundaries">

</td>
</tr>
</table>


---

## 🟡 Running Lane Detection

Before starting lane detection, ensure that:

1. The TurtleBot3 is powered on.
2. Camera images are being published.
3. Image compensation is running.
4. Image projection is running.
5. The ROS2 workspace has been sourced.

```

### Verify Lane Detection

```bash
ros2 topic echo /detect/lane
```

Measure the lane detector publishing frequency:

```bash
ros2 topic hz /detect/lane
```


---

## 🎮 Lane Following Control

The project includes multiple lane-control implementations.

### 1. Baseline Lane Controller

```bash
ros2 run turtlebot3_autorace_mission control_lane
```
---

## 🧠 Lane Following Control Strategy

The controller uses lane geometry to determine the
robot's steering and forward velocity.

### Lane Center Error

The horizontal lane-center error can be expressed as:

\[
e = x_{\mathrm{lane}} - x_{\mathrm{reference}}
\]

where:

- \(x_{\mathrm{lane}}\) is the estimated lane center.
- \(x_{\mathrm{reference}}\) is the desired image reference.
- \(e\) is the horizontal lane-center error.

A simple proportional-derivative steering formulation is:

\[
\omega = -K_p e - K_d \frac{de}{dt}
\]

where:

- \(\omega\) is the angular velocity command.
- \(K_p\) is the proportional gain.
- \(K_d\) is the derivative gain.

p align="center">
  <img src="images/turtlebot3.jpg" width="650" alt="TurtleBot3 AutoRace">
</p>
The sign convention depends on the coordinate system
and controller implementation.

The implemented controllers may also use additional
lane geometry and safety constraints.


## 📊 Results and Evaluation

The project is evaluated using physical TurtleBot3
AutoRace experiments.

### Evaluation Criteria

- Successful lane following.
- Lane-center tracking error.
- Ability to navigate straight and curved sections.
- Lane detection stability.

---

## 🎬 Demonstration Videos

This section will contain recordings from the
physical TurtleBot3 Burger.

### 🏁 Demo 1 — Complete Autonomous Lap

Demonstration of the complete lane-following system
on the AutoRace track.

<!-- Replace the placeholder with your actual video link. -->



## 🧪 Development Workflow

The project follows an iterative development process.

```mermaid
flowchart LR
    A["Camera Setup"] --> B["Camera Calibration"]
    B --> C["Image Preprocessing"]
    C --> D["Lane Detection"]
    D --> E["Lane Control"]
    E --> F["Physical Testing"]
    F --> G["Performance Analysis"]
    G --> H["Parameter Refinement"]
    H --> F

    style A fill:#dbeafe,stroke:#2563eb,color:#111827
    style B fill:#dbeafe,stroke:#2563eb,color:#111827
    style C fill:#dcfce7,stroke:#16a34a,color:#111827
    style D fill:#fef9c3,stroke:#ca8a04,color:#111827
    style E fill:#fce7f3,stroke:#db2777,color:#111827
    style F fill:#e0e7ff,stroke:#4f46e5,color:#111827
    style G fill:#e0e7ff,stroke:#4f46e5,color:#111827
    style H fill:#e0e7ff,stroke:#4f46e5,color:#111827
```

---

## 🔮 Future Improvements

Potential improvements include:

- More reliable lane detection under challenging lighting.
- Reduced image-processing latency.
- Curvature-aware velocity planning.
- Improved sharp-turn anticipation.
- Systematic controller parameter optimization.
- Quantitative evaluation of tracking accuracy.
- Comparison with learning-based perception methods.

### Part II — Self-Supervised Visual Perception

Part II investigates self-supervised representation
learning for improved visual robustness using DinoV2 model.

The objective is to explore learning-based alternatives
to manually labeled lane datasets.

Part II is developed separately from the classical
computer-vision implementation documented here.

---

## 📚 References

1. **ROBOTIS — TurtleBot3 AutoRace**

   https://emanual.robotis.com/docs/en/platform/turtlebot3/autonomous_driving/

2. **ROBOTIS — TurtleBot3 Documentation**

   https://emanual.robotis.com/docs/en/platform/turtlebot3/overview/

3. **ROS2 Humble Documentation**

   https://docs.ros.org/en/humble/

4. **OpenCV Documentation**

   https://docs.opencv.org/4.x/

5. **ROS2 Quality of Service**

   https://docs.ros.org/en/humble/Concepts/Intermediate/About-Quality-of-Service-Settings.html

---

## 📄 Acknowledgments

This project builds on the ROBOTIS TurtleBot3 AutoRace
framework and the open-source ROS2 robotics ecosystem.

The implementation has been adapted and extended for
experimentation with autonomous lane following on a
physical TurtleBot3 Burger.

---

<div align="center">

### 🏎️ TurtleBot3 AutoRace — Part I

**Autonomous Lane Following | ROS2 Humble | Computer Vision**

*From camera perception to autonomous robot navigation.*

</div>

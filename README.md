# Wheelchair Lite

ROS 2 Jazzy based workspace for RRC wheelchair with less bloat.

## Prerequisites

- **Linux Host** (tested on **Ubuntu 22.04 / 24.04** and **Fedora**)
- **VS Code**
- **Dev Containers / Remote Development Extension** by Microsoft (inside VS Code)
- **Docker Installation**
  ```bash
  # Install Docker using convenience script
  curl -fsSL https://get.docker.com -o get-docker.sh
  sudo sh ./get-docker.sh

  # Post-install configuration
  sudo groupadd docker
  sudo usermod -aG docker $USER

  # Verify if Docker service is enabled
  sudo systemctl is-enabled docker

  # If not enable it
  sudo systemctl enable docker.service
  sudo systemctl enable containerd.service
  ```

> [!IMPORTANT]
> **Reboot before proceeding further** so group membership (`docker`) takes effect.

```bash
# GHCR Authentication (if the image is private)
echo "<YOUR_GITHUB_PAT>" | docker login ghcr.io -u <YOUR_GITHUB_USERID> --password-stdin
```

### Enabling GPU Support

- [**Install the NVIDIA Container Toolkit**](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html)

---

## Hardware Setup

**Motor Controller: Kangaroo X2**
- Connect via USB (`/dev/ttyACM0`).
- Ensure your user has serial permissions (or grant access on the host):
  ```bash
  sudo usermod -aG dialout $USER
  # Or temporarily:
  sudo chmod 777 /dev/ttyACM0
  ```

**Joystick: Xbox / RedGear Controller**
- Plug in via USB / wireless dongle (`/dev/input/js0`).
- **Enable button:** Start (`button 7`) | **Turbo button:** RB (`button 5`)

**RGB-D Camera: Intel RealSense D455**
- Plug in via USB 3.2 Type-C cable (no extra host setup required).

**3D LiDAR: Livox Mid-360**
1. Create a new Ethernet network profile named **"Livox"**
2. Configure static IPv4:
   - **IP Address:** `192.168.1.5`
   - **Netmask:** `255.255.255.0`


---

## How to Use

### 1. Set `ROS_DOMAIN_ID`
Update `ROS_DOMAIN_ID` to a unique number between `0` and `101` inside `compose.yaml` (see the [ROS 2 Docs](https://docs.ros.org/en/jazzy/Concepts/Intermediate/About-Domain-ID.html)):

```yaml
environment:
  ROS_DOMAIN_ID: "76" # Change to your unique ID (0 - 101)
```

### 2. Enter the Dev Container
- Open the Command Palette (`Ctrl+Shift+P`)
- Select **Dev Containers: Rebuild and Reopen in Container**
- Choose your configuration:

  | Development Container | System Requirement | Use Case |
  | :-------------------- | :----------------- | :------- |
  | **Wheelchair Lite (GPU)** | x86_64 with NVIDIA GPU | GPU inference, perception, RViz2 |
  | **Wheelchair Lite (CPU)** | x86_64 CPU-only | Lightweight base control & bringup |

### 3. Build Workspace and Source
```bash
cd ~/wheelchair_lite
colcon build --symlink-install
source install/setup.bash
```

### 4. Launch

- **Wheelchair base + joystick teleop:**
  ```bash
  ros2 launch wheelchair_bringup wheelchair.launch.py
  ```
  Optional arguments: `use_joy:=false` | `use_rviz:=true`

- **Sensors (RealSense D455 + Livox Mid-360):**
  ```bash
  ros2 launch wheelchair_bringup wheelchair_sensors.launch.py
  ```
  Optional argument: `use_rviz:=false`

- **Keyboard teleop:**
  ```bash
  ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true -r cmd_vel:=/cmd_vel_keyboard
  ```
## Using Docker Compose (CLI without VS Code)

Run all commands from the repository root (`wheelchair-lite/`). Replace `gpu` with `cpu` if running on a machine without an NVIDIA GPU.

### 0. Verify Docker Compose CLI
Make sure the Docker Compose v2 plugin is installed and your `compose.yaml` is valid:
```bash
docker compose version
docker compose config --quiet && echo "compose.yaml is valid"
```

### 1. Start the Container
Allow local Docker containers to connect to your host display (for RViz2), then start the service in the background:
```bash
xhost +local:docker
docker compose up -d gpu
```

### 2. First-Time Workspace Setup (Permissions & Build)
Run this once after creating a fresh container. When Docker mounts `src/`, it creates `/home/ubuntu/wheelchair_lite` owned by `root`, so ownership must be fixed before `colcon` can create `build/`, `install/`, and `log/`:
```bash
docker compose exec gpu bash -c "
  sudo chown -R ubuntu:ubuntu /home/ubuntu/wheelchair_lite &&
  source /opt/ros/jazzy/setup.bash &&
  cd /home/ubuntu/wheelchair_lite &&
  colcon build --symlink-install
"
```

### 3. Open a Shell or Run Launch Files

* **Open an interactive terminal inside the container:**
  ```bash
  docker compose exec gpu bash
  ```
  Inside the container, source the workspace and run any ROS 2 command:
  ```bash
  source /opt/ros/jazzy/setup.bash
  source /home/ubuntu/wheelchair_lite/install/setup.bash
  ```

* **Or launch directly from the host:**
  ```bash
  # Wheelchair base + joystick teleop
  docker compose exec gpu bash -c "
    source /opt/ros/jazzy/setup.bash &&
    source /home/ubuntu/wheelchair_lite/install/setup.bash &&
    ros2 launch wheelchair_bringup wheelchair.launch.py
  "

  # Sensors (RealSense D455 + Livox Mid-360) with RViz2
  docker compose exec gpu bash -c "
    source /opt/ros/jazzy/setup.bash &&
    source /home/ubuntu/wheelchair_lite/install/setup.bash &&
    ros2 launch wheelchair_bringup wheelchair_sensors.launch.py use_rviz:=true
  "

  # Keyboard teleop (TwistStamped)
  docker compose exec -it gpu bash -c "
    source /opt/ros/jazzy/setup.bash &&
    source /home/ubuntu/wheelchair_lite/install/setup.bash &&
    ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true -r cmd_vel:=/cmd_vel_keyboard
  "
  ```

### 4. Stop or Remove the Container

| Command | Effect |
| :--- | :--- |
| `docker compose stop gpu` | Stops the container while preserving `build/`, `install/`, and `chown` permissions for the next `docker compose up -d gpu` |
| `docker compose down` | Stops **and deletes** the container. Your host `src/` files are untouched, but you will need to re-run Step 2 (`chown` + `colcon build`) next time |


### Key Topics

| Topic | Type | Description |
| :---- | :--- | :---------- |
| `/cmd_vel` | `geometry_msgs/msg/TwistStamped` | Final muxed velocity command to base controller |
| `/cmd_vel_joy` | `geometry_msgs/msg/TwistStamped` | Joystick teleop input (priority 90) |
| `/cmd_vel_keyboard` | `geometry_msgs/msg/TwistStamped` | Keyboard teleop input (priority 100) |
| `/cmd_vel_nav` | `geometry_msgs/msg/TwistStamped` | Navigation stack input (priority 10) |
| `/odom` | `nav_msgs/msg/Odometry` | Wheel odometry from `wheelchair_base_controller` |

### Workspace Shortcuts

| Command | Action |
| :------ | :----- |
| `wsb` | Builds the workspace  |
| `wss` | Sources the workspace |
| `wsd` | Deletes `build/`, `install/`, and `log/` for a clean rebuild |
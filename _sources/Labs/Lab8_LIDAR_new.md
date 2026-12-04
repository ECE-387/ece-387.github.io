# 🔬 Lab8: LiDAR

## 📌 Objectives
- Students should be able to convert LiDAR range data from polar to Cartesian coordinates.
- Students should be able to estimate the position and direction of a wall with a least-squares line fit.
- Students should be able to compute a lateral offset and heading error from two walls and use them in a proportional controller.
- Students should be able to visualize detected walls in RViz and test their implementation in Gazebo.
- Students should be able to use ROS2 launch files to manage multiple nodes efficiently.

## 📜 Overview

In this lab, we’ll enable our robot to follow a corridor using LiDAR. While various sensors like cameras, sonar, and infrared can detect objects, we’ll focus on LiDAR due to its affordability and effectiveness.

Our robots carry a Robotis **LDS-02** or the newer **LDS-03**, a 360-degree laser distance sensor. Instead of looking up specifications, measure them: once the robot is running, `ros2 topic echo /scan --once` shows `angle_min`, `angle_max`, `angle_increment`, `range_min` and `range_max`. Write these down; you will need them.

```{image} ./figures/rplidar.png
:width: 300
:align: center
```

### 📹 How LiDAR Works
<center>
<iframe width="560" height="315" src="https://www.youtube.com/embed/EYbhNSUnIdU?si=idFVZOttywfaJ_Ys" title="YouTube video player" frameborder="0" allowfullscreen></iframe>
</center>

### 📹 TurtleBot3 LiDAR Example
<center>
<iframe width="560" height="315" src="https://www.youtube.com/embed/9oic8aT3wIc?si=nedLzJ4oj7beh2Xk" title="YouTube video player" frameborder="0" allowfullscreen></iframe>
</center>

### 🧭 The Idea: Two Walls, Two Numbers

You do not need machine learning to follow a corridor. Looking only at the points to the **left** and to the **right** of the robot, we can ask two questions:

1. **Where is the centre of the corridor?** (lateral offset)
2. **Is the robot pointing along the corridor?** (heading error)

The robot frame has $x$ pointing forward and $y$ pointing left, and a LiDAR beam at bearing $a$ with range $r$ hits the point

$$x = r\cos a, \qquad y = r\sin a .$$

Take the points with bearings between $45°$ and $135°$ (the left wall) and fit a line $y = m x + b$ through them with ordinary least squares. Then:

- $b$ is the distance from the robot to the left wall (the line's $y$ at $x = 0$), and $\arctan(m)$ is the angle of that wall relative to the robot's heading.
- Do the same for the right wall (bearings $-135°$ to $-45°$). Now $b$ is negative.

Averaging the two walls gives the centre line:

$$\text{offset} = \frac{b_\text{left} + b_\text{right}}{2}, \qquad \text{heading error} = \frac{\arctan m_\text{left} + \arctan m_\text{right}}{2}$$

Both are **positive when the centre line is to the robot's left**. A proportional controller turns toward it:

$$\omega = k_h\cdot \text{heading error} + k_d\cdot \text{offset}$$

In one line of NumPy, `m, b = np.polyfit(x, y, 1)` does the fit. That is the whole algorithm.

## 🌱 Pre-Lab: Setting Up and Testing LiDAR

Before we dive into wall detection, we need to ensure that our setup is working correctly.

(Lidar:Launch)=
### Using ROS2 Launch Files

Managing multiple ROS nodes can become overwhelming, especially as our system grows. Instead of running each node in separate terminals, we’ll use ROS2 launch files to simplify the process.

1. **Navigate to Your Package**: Open a terminal and move to the `lab4_gamepad` package.
   ```bash
   cd ~/master_ws/src/ece387_ws/lab4_gamepad
   ```

2. **Create a Launch Directory**: Create a `launch` directory:

3. **Create a Launch File**: Inside the `launch` directory, create a new file named `gamepad.launch.py`:

4. **Open the File in VS Code**: Open the newly created file in your code editor.

5. **Copy and Paste the Following Code**:
   ```python
   import launch
   import launch_ros.actions

   def generate_launch_description():
       """
       Launches the gamepad node from lab4_gamepad
       and the joy_node from the joy package.
       """
       return launch.LaunchDescription([
           launch_ros.actions.Node(
               package='joy',
               executable='joy_node',
               name='joy_node',
               output='screen'
           ),
           launch_ros.actions.Node(
               package='lab4_gamepad',
               executable='gamepad',
               name='gamepad_node',
               output='screen'
           ),
       ])
   ```
6. **Modify `setup.py` to Include the Launch File**: Open `setup.py` and add:
   ```python
   import os
   from glob import glob
   ```
   Then, add this line inside `data_files`:
   ```python
   (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
   ```
7. **Update `package.xml`**: Ensure the dependencies include:
   ```xml
   <depend>launch</depend>
   <depend>launch_ros</depend>
   ```
8. **Build the Package**:
   ```bash
   ccbuild --packages-select lab4_gamepad
   ```
9. **Run the Launch File**:
   ```bash
   ros2 launch lab4_gamepad gamepad.1aunch.py
   ```
10. **Verify Nodes Are Running**:
    ```bash
    ros2 node list
    ```
    You should see `gamepad_node` and `joy_node` listed.


### Open the Square-Path Simulation

1. Download the [`square path Gazebo files`](../files/squarepath_gazebo.tar.xz). Extract the files and move them inside the appropriate directories in `~/master_ws/src/turtlebot3_simulations/turtlebot3_gazebo`. Ensure each new directory is moved to the existing directory with the same name.
1. Return to the ROS2 workspace root and build the package or simply run `ccbuild`.

1. Open the Gazebo simulation:
    ```bash
    ros2 launch turtlebot3_gazebo square_path.launch.py
    ```
    It will open the Gazebo simulation as shown in the figure below.
    ```{image} ./figures/Lab8_SquarePathGazebo.png
    :width: 500  
    :align: center  
    ```  

1. Type the following and observe the command output:
    ```bash
    ros2 topic list
    ros2 topic info /scan
    ros2 topic echo /scan
    ```  

1. Find the message type of the `/scan` topic:
    ```bash
    ros2 topic type /scan
    ```
    Then, examine the details of the message type.

1. Open the RViz visualization tool:
    ```bash
    ros2 launch turtlebot3_bringup rviz.launch.py
    ```
    This should open an RViz window where we can visualize ROS components of our system. In the `Displays` menu on the left, you should see two submenus of interest: `LaserScan` and `RobotModel`. These allow us to depict the TurtleBot3 and LiDAR data. You should see red dots fill the **rviz** map where obstacles exist, as shown below.
    ```{image} ./figures/Lab8_SquarePathRViz.png
    :width: 500  
    :align: center  
    ```  



### Explore the Scan Data

1. Look at one message and note the fields:
    ```bash
    ros2 topic echo /scan --once
    ```
    - `ranges[0]` is the beam straight ahead. Bearings increase counter-clockwise, so a quarter of the way through the array is the robot's left.
    - Beams with no return are reported as `inf` (or `0.0` on some drivers). They must be removed before any math.
1. In RViz, wave your hand beside the robot and watch which points move. Which index range corresponds to your hand?

## 💻 Lab Procedure: LiDAR-Based Wall Following

Follow the steps below to set up your ROS 2 package, implement the required scripts, and run the simulation or real robot.

### Setting Up Your ROS2 Package

1. **Navigate to Your Workspace:**
   ```bash
   cd ~/master_ws/src/ece387_ws
   ```

1. **Create a New ROS2 Package:** Create a new package named `lab8_lidar` with the BSD-3 license:
   ```bash
   ros2 pkg create --build-type ament_python --license BSD-3-Clause lab8_lidar
   ```

1. **Add Dependencies:** Edit `package.xml` to include:
    ```xml
    <depend>rclpy</depend>
    <depend>sensor_msgs</depend>
    <depend>geometry_msgs</depend>
    <depend>std_msgs</depend>
    <depend>visualization_msgs</depend>
    <depend>python3-numpy</depend>
    ```

1. **Download Required Scripts**: Download the following scripts, rename them (remove `_new`), and save them in the `lab8_lidar/lab8_lidar` directory:

   - [`wall_detector_new.py`](../files/wall_detector_new.py)
   - [`line_follower_new.py`](../files/line_follower_new.py)

1. **Modify `setup.py`**: Add both scripts under `entry_points`.

### Implementing the Python Scripts

1. **Complete `wall_detector.py`**
   There are only a handful of TODOs, in this order:
   - Subscribe to `/scan` with the provided `qos_profile`.
   - `side_points`: polar to Cartesian.
   - `fit_wall`: one call to `np.polyfit`.
   - `wall_errors`: average the two walls into `lateral_offset` and `heading_error`.
   - Publish the two numbers as a `Vector3` on `wall_error`, and publish the centre line for RViz.

   Before running anything on the robot, test `wall_errors` on paper: if the robot is $0.1$ m to the **left** of the corridor centre, should the offset be positive or negative? Then check that your answer matches the code's convention (positive means the centre line is to the robot's left).

2. **Complete `line_follower.py`**
   Subscribe to `wall_error`, compute `gamma = kh*heading + kd*offset`, clip it, and publish a `Twist` with a constant forward speed.

3. **Build the Package**
   ```bash
   ccbuild --packages-select lab8_lidar
   ```

### **Running the Simulation**

1. **Launch Gazebo with TurtleBot3** Start the Gazebo simulation with the TurtleBot3 robot:
   ```bash
   ros2 launch turtlebot3_gazebo square_path.launch.py
   ```

2. **Open RViz for Visualization**
   ```bash
   ros2 launch turtlebot3_bringup rviz.launch.py
   ```

3. **Run the Wall Detector Node**
   ```bash
   ros2 run lab8_lidar wall_detector
   ```

4. **Observe the Detected Walls in RViz**
   - Unselect `TF` and `Odometry` in RViz.
   - Click the `Add` button in the bottom left of the RViz window, select the `By topic` tab, and add the `Marker` messages under the `/center_line` and `/wall_markers` topics.
   - The blue lines should lie on the two walls and the green line should run down the middle.

5. **Check the Numbers** Print the errors while you push the robot around by hand (gamepad):
   ```bash
   ros2 topic echo /wall_error
   ```
   Verify the signs: when the robot is left of centre, `x` must be negative; when it is rotated to the left of the corridor, `y` must be negative.

6. **Run the Line Follower Node**
   ```bash
   ros2 run lab8_lidar line_follower
   ```
   Also launch `gamepad.launch.py` and relinquish control (button A).

7. **Tune the Controller Gains**
   Adjust `kh` and `kd` in `line_follower.py`. Start small. Too large and the robot weaves from wall to wall; too small and it drifts into one wall. Record at least three settings and describe what you saw.

### Running the Real Robot

1. **Close the Gazebo Simulation** Never run the simulation and the real robot simultaneously.

2. **Reopen RViz**
   ```bash
   ros2 launch turtlebot3_bringup rviz.launch.py
   ```

3. **Run the Wall Detector Node**
   ```bash
   ros2 run lab8_lidar wall_detector
   ```
   Because the starter code already uses `BEST_EFFORT` reliability, you should not see a QoS warning. If you do, compare `ros2 topic info /scan --verbose` with your subscription's QoS.

4. **Run the Line Follower Node**
   ```bash
   ros2 run lab8_lidar line_follower
   ```

5. **Demo the Robot** Demonstrate the robot following the walls in a straight path. **Ensure the robot starts 10 cm off the center line and about 15° rotated.**

<center>
<iframe width="560" height="315" src="https://www.youtube.com/embed/yf1iLbKwU3E?si=f9wdUHjrpu-KqkSU" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
</center>

### 🔭 Think About It

- What happens at the end of the corridor, or at a doorway, where one wall disappears? What does the node do, and what *should* a robot do?
- A single glitchy reading (a chair leg, a reflection) lies far from the wall. How much does it move a least-squares line? What could you use instead of a plain fit to ignore such outliers? (Hint: the earlier version of this lab used RANSAC for exactly this reason.)

## 🚚 Deliverables

1. **[20 Points] Complete the `wall_detector.py` Script**
    - Ensure the script is fully functional and implements all required features.
    - Push your code to GitHub and confirm that it has been successfully uploaded.
    **NOTE:** _If the instructor can't find your code in your repository, you will receive a grade of 0 for the coding part._

2. **[15 Points] Complete the `line_follower.py` Script**
    - Ensure the script is fully functional and implements all required features.
    - Push your code to GitHub and confirm that it has been successfully uploaded.
    **NOTE:** _If the instructor can't find your code in your repository, you will receive a grade of 0 for the coding part._

3. **[15 Points] Demonstration**
    - Show the robot successfully move between two walls.

4. **[5 Points] Gain Table**
    - Report your three tuned `(kh, kd)` settings and what happened with each.

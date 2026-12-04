# 🔬 Lab6: Odometry-Based Navigation

## 📌 Objectives
- Students should be able to describe how IMU data is used in ROS2 and interpret IMU messages.
- Students should be able to set up and analyze IMU (`/imu`) and odometry (`/odom`) topics in ROS2.
- Students should be able to modify a ROS2 gamepad node to relinquish and regain robot control using button presses.
- Students should be able to reset the TurtleBot3 odometry to the origin from the command line with a ROS2 service.
- Students should be able to implement a ROS2 Python node that navigates a robot to a goal using odometry (whose heading is derived from the IMU).
- Students should be able to evaluate and analyze errors in robot navigation and suggest potential improvements.

## 📜 Overview
In real-world robotics, an Inertial Measurement Unit (IMU) is essential for tracking motion by measuring orientation, angular velocity, and linear acceleration. The [ICM-20648 6-Axis MEMS MotionTracking Device](https://invensense.tdk.com/products/motion-tracking/6-axis/icm-20648/) from TDK integrates a 3-axis gyroscope, a 3-axis accelerometer, and a Digital Motion Processor (DMP). This IMU is embedded in the OpenCR1.0 board, an open-source robot controller featuring an ARM Cortex-M7 processor. The OpenCR board applies an Extended Kalman Filter (EKF) to fuse sensor data, generating IMU estimates at 170 Hz.

```{image} ./figures/IMU.jpg
:width: 380
:align: center
```
<br>
The IMU significantly enhances navigation accuracy when combined with odometry. It helps estimate the robot's position over time and improves localization.

```{admonition} How /odom and /imu relate on the TurtleBot3
:class: note
The `turtlebot3_node` driver computes position from the wheel encoders, but it takes the **heading (yaw) from the IMU** (`use_imu: true` in the robot's parameter file). So the yaw you read from `/odom` is already IMU-based. This means a navigation node only needs `/odom`.

The driver also offers two services that put the odometry back to the origin (x = y = yaw = 0) **without restarting the robot**:

- `/reset_odometry`: zeroes the pose and velocities immediately.
- `/reset`: re-calibrates the gyro (the call takes about 5 seconds, keep the robot still) and then zeroes the odometry.

Both are `std_srvs/srv/Trigger` services. The raw `/imu` orientation is **not** zeroed by these services, so read your pose from `/odom` when you need "relative to where I started".
```

<br>

```{image} ./figures/TurtleBot3_Coordinates.png
:width: 280
:align: center
```
<br>

As we discussed earlier, multiple sensors work together to estimate the TurtleBot3's attitude and heading. These sensors are highly sensitive to magnetic fields, which can vary depending on the location and the device. Even everyday electronic components, including those on the OpenCR board, generate small magnetic fields. Although the IMU is placed at the center of the robot for optimal performance, it is still exposed to various magnetic interferences.

Fortunately, the TurtleBot3 developers anticipated this issue. Each time you run the serial node to connect to the robot, the IMU automatically calibrates itself, ensuring more accurate readings.


## 🌱 Pre-Lab: Testing the IMU  

### Step 1: Launch the TurtleBot3 Simulation

1. Open a terminal and start the TurtleBot3 simulation in Gazebo:

   ```bash
   $ ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
   ```

### Step 2: Verify Communication with the Master

1. Ensure the TurtleBot3 is properly communicating with the Master by listing active topics:

   ```bash
   $ ros2 topic list
   ```
1. You should see the following topics, including `/imu` and `/odom`:
   ```bash
   /battery_state
   /cmd_vel
   /imu
   /joint_states
   /magnetic_field
   /odom   
   /tf_static
    ```

### Step 3: Examine the `/imu` and `/odom` Topics
1. Run the `gamepad` and `joy` nodes.
1. Observe the IMU and odometry data in real-time as you move the robot:

    ```bash
    $ ros2 topic echo /imu
    $ ros2 topic echo /odom
    ```
    Pay close attention to the nested fields. Be careful not to confuse the different `pose` hierarchies within the Imu and Odom messages.

1. Compare the two orientations. Both topics use quaternions. After you have driven and turned the robot for a while, look at the yaw in `/odom` and in `/imu`. They are close but not identical. Remember this when you analyze your results.

1. Inspect the underlying message definitions so you know how to access these fields in your code:

   ```bash
   ros2 interface show <message_type>
   ```

   You can find the appropriate <message_type> by running:

   ```bash
   $ ros2 topic info <topic_name>
   ```

### Step 4: Visualizing Data in `rqt`
1. Open `rqt`:

    ```bash
    $ rqt
    ```
1. Monitor `/imu` and `/odom` data in `rqt` while moving the robot.
1. Compare the pose data from Gazebo and `rqt`, noting how simulation noise affects readings.
1. Monitor the `/imu` and `/odom` topics using `rqt` as you move the robot in Gazebo.
1. In Gazebo, go to `Models` > `burger`, then in the `property` section, select `pose` to view the robot's position and orientation in roll-pitch-yaw format.
1. In `rqt`, enable the `Topic Monitor` and activate the `/imu` and `/odom` topics to track orientation and position in real time.
1. Note that orientation in `rqt` is shown using quaternions.
1. The pose values in Gazebo and rqt are not the same. Gazebo simulation publishes position and orientation with noise. By default, Gazebo adds Gaussian noise to the data generated by its sensors to simulate real-world conditions.




<!-- ### Setting up Team Repository.

1. Go to [Create a Team Repository within GitHub Classroom](TeamRepo) to setup a new GitHub repository for your team. 
2. Move the `Lab4_gamepad` directory from the `ece387_lastname` directory to `ece387_ws`. You no longer need the old code. Push all the code in the `ece387_lastname` directory to your GitHub repository as a backup and delete the `ece387_lastname` directory.  
3. Navigate to your ROS2 workspace, `~/master_ws` and remove the old files by running
   ```bash
   $ rm -rf install/ build/ log/
   ```
4. Ensure you still have the `turtlebot3_simulations` and `ece387_ws` directories within the `src` directory.
5. Rebuild the local packages
   ```bash
   $ colcon build --symlink-1nstall
   ```
 -->

   
## 💻 Lab Procedure

In this lab, you will create a ROS2 Python package that enables the TurtleBot3 to navigate to a desired **location and orientation** using the **odometry (`/odom`)** topic. The odometry heading comes from the IMU, so you get both the wheel-based position and the IMU-based heading from a single topic.

### 🛠 Update `.bashrc` for Easier Builds

To avoid common mistakes when running `colcon build`, follow these steps to streamline your workflow. This will ensure that `colcon build` is always run in the correct directory and that the necessary setup file is sourced automatically.

1. Use `gedit` to open the `.bashrc` file:
   ```bash
   $ gedit ~/.bashrc
   ```

1. Near the bottom the `.bashrc` file, look for the following functions. If they are not already present, add them.

   ```bash
   # Function to build with optional arguments
   function ccbuild() {
       cd ~/master_ws && colcon build --symlink-install "$@"
       source ~/master_ws/install/setup.bash
   }

   # Export the function to make it available in the shell
   export -f ccbuild
   ```

1. Save the file, close the editor, and restart your terminal for the changes to take effect.

1. Instead of manually navigating to `~/master_ws`, running `colcon build --symlink-install`, and sourcing `install/setup.bash`, you can now simply run
   ```bash
   $ ccbuild
   ```
   This ensures the build process is executed correctly every time and and sources the necessary setup file.

1. You can also pass arguments to `colcon build` through the `ccbuild` function. For example:
   ```bash
   $ ccbuild --packages-select lab6_nav
   ```
    This builds only the `lab6_nav` package, saving time by skipping previously built packages.

1. By following these steps, you'll streamline your workflow and minimize build-related errors.

### 🛠 Testing IMU on the Physical Robot

To test the IMU on the physical robot, follow these steps:

1. Use SSH to launch the `robot.launch.py` file on the robot.
1. Start the `gamepad` and `joy` nodes on your master computer.
1. As you move the robot in Gazebo, monitor the `/imu` and `/odom` topics using:
   ```bash
   $ ros2 topic echo /imu
   ```
   ```bash
   $ ros2 topic echo /odom
   ```
1. The raw output of these topics can be overwhelming. Use the following commands to filter and display only the relevant sections:
   ```bash
   ros2 topic echo /imu | grep -A 4 'orientation'
   ```
   ```bash
   ros2 topic echo /odom | grep -A 3 'position'
   ```
   - The `-A` option in `grep` stands for "after context." It displays the specified number of lines following the matching line.
   - For `/imu`, this command shows the `orientation` section and the next 4 lines.
   - For `/odom`, it shows the `position` section and the next 3 lines.

1. **Convert quaternions to Euler angles:** Both topics use quaternions to represent orientation, which are not human-readable. For a robot driving on a flat floor, only the rotation about the z axis (yaw) matters, and it is computed from the quaternion $(x, y, z, w)$ as

   $$\text{yaw} = \operatorname{atan2}\big(2(wz + xy),\; 1 - 2(y^2 + z^2)\big)$$

   You will implement this one-line formula yourself in `move2goal.py`. No extra libraries are needed.

### 🛠 Reset the Odometry (No Reboot Needed)

1. With the robot running (`robot.launch.py`), drive it a short distance with the gamepad and watch the position:
   ```bash
   $ ros2 topic echo /odom --field pose.pose.position
   ```
1. In another terminal, reset the odometry:
   ```bash
   $ ros2 service call /reset_odometry std_srvs/srv/Trigger
   ```
   The position in the first terminal jumps back to `x: 0.0, y: 0.0`. Check the yaw too (`--field pose.pose.orientation`): the robot's current heading is now the new "0°".
1. Try the heavier version, with the robot standing still:
   ```bash
   $ ros2 service call /reset std_srvs/srv/Trigger
   ```
   It takes about 5 seconds because it also re-calibrates the gyro.
1. **From now on, reset the odometry before every demo run.**

```{note}
The Gazebo simulation does not provide `/reset_odometry`. In simulation, restart Gazebo (or use *Edit → Reset Model Poses*) to start from the origin again.
```


### 🛠 Modify `gamepad.py` to Include Control Relinquishment

In this section, you'll modify the `gamepad.py` script to add functionality for relinquishing and regaining control of the robot. This will allow users to toggle control states using specific gamepad buttons.

1. Locate and open the `gamepad.py` file.
1. In the constructor of the `Gamepad` class, add the following attributes:
   ```python
   # Flag to track control status (default: True)
   self.has_control = True

   # Create a publisher for control relinquishment messages.
   # - Publishes to the 'ctrl_relinq' topic.
   # - Uses Bool messages to indicate control status.
   # - Queue size of 1 ensures only the latest control state is kept.
   self.ctrl_pub = self.create_publisher(Bool, 'ctrl_relinq', 1)
   ```

1. In the `joy_callback` method, implement the following logic to toggle control using buttons A (Green) and B (Red):
   ```python
   # Create a new Bool message for "control relinquishment status"
   relinquish = Bool()

   # TODO: Check if the RC (Remote Control) has control and button A (Green) is pressed
       # Set control flag to False (relinquish control)
       # Change "control status" to relinquished.
       # Publish the control status
       
       # Log status update
       self.get_logger().info("RC has relinquished control.")  

   # TODO: Check if RC does not have control and button B (Red) is pressed
       # Set control flag to True (regain control)
       # Set control status to regained.
       # Publish the control status
       
       # Log status update
       self.get_logger().info("RC has taken over control.")  

   # If control is relinquished, stop further processing
   if not self.has_control:
       return
   ```

1. From the gamepad node's standpoint, this addition introduces a simple control‑ownership mechanism. The node now keeps track of whether the remote operator currently "has control" of the robot. When the user presses the A (Green) button, the node publishes a message indicating that control has been relinquished. When the B (Red) button is pressed, it publishes a message indicating that control has been regained.

   The `has_control` flag ensures that once control is relinquished, the node stops processing joystick commands entirely, preventing unintended motion. This makes the gamepad node responsible not only for reading joystick input but also for broadcasting the robot's control state to the rest of the system.
 
   This is a common safety practice in robotics to halt autonomous tasks a robot is executing.  Another safety practice is to integrating an easily accessible emergency stop switch that cuts off the main power to the robot.  


1. Test the gamepad node:
   - Run the gamepad node.
   - Open another terminal and monitor the `cmd_vel` topic.
   - Press **button A** on the gamepad and verify that control is relinquished (no movement commands should be published by the gamepad).
   - Press **button B** and verify that control is regained (movement commands should be published again).
   - Check the `ctrl_relinq` topic to confirm that control status messages are being published.


### **Create a New ROS2 Package**

1. Open a terminal and navigate to the `src` directory of your workspace:
   ```bash
   $ cd ~/master_ws/src/ece387_ws
   ```

1. Use the following command to create a new ROS2 package named `lab6_nav`:
   ```bash
   $ ros2 pkg create lab6_nav --build-type ament_python --dependencies rclpy geometry_msgs nav_msgs std_msgs
   ```
   - **Dependencies:**
     - `rclpy`: ROS2 Python API.
     - `geometry_msgs`: For `Twist` messages (velocity commands).
     - `nav_msgs`: For `Odometry` messages.
     - `std_msgs`: For `Bool` messages (control status).

1. Download the [`move2goal_new.py`](../files/move2goal_new.py) (rename it to `move2goal.py`) file and save it in the `lab6_nav` package directory:
   ```
   ~/master_ws/src/ece387_ws/lab6_nav/lab6_nav/
   ```

1. Open the `setup.py` file and modify the `entry_points` section to include the `move2goal` script:
   ```python
   entry_points={
       'console_scripts': [
           'move2goal = lab6_nav.move2goal:main',
       ],
   },
   ```

1. Build the package using the `ccbuild` command:
   ```bash
   ccbuild
   ```

### **Implement the `move2goal.py` Script**

The `move2goal.py` script will control the TurtleBot3 to move to a specified goal location and orientation. Follow these steps to complete the implementation:

1. Initialize publishers and subscribers.
    - **Publisher:** Create a publisher for `/cmd_vel` to send velocity commands to the robot.
    - **Subscribers:** Subscribe to:
        - `/odom` to track the robot's position and heading.
        - `/ctrl_relinq` to check if the node has control.

1. Implement the `yaw_from_quaternion` function
    - Use the formula from the pre-lab. It takes a `geometry_msgs/Quaternion` and returns the yaw in radians.

1. Implement the `odom_callback` function
    - Extract the `x` and `y` position from the received `Odometry` message.
    - Compute `yaw` from `msg.pose.pose.orientation` with `yaw_from_quaternion`.

1. Implement the `ctrl_relinq_callback` function
    - Update the `self.has_control` flag based on the received `Bool` message.
    - Log a message indicating whether control is taken or relinquished.


   From the robot's standpoint, `self.has_control` acts as a permission gate. When this flag becomes False, the robot immediately stops generating motion commands, ensuring that autonomous behavior halts the moment control is taken away. When the flag is True, the robot is allowed to continue computing and publishing `/cmd_vel` commands toward the goal. In other words, the flag tells the robot whether it is allowed to act.

   The gamepad node is the source of control decisions—it sets the control state based on button presses and publishes that state on the `ctrl_relinq` topic. The robot (via `move2goal.py`) is the consumer of that decision—it listens, updates its own `self.has_control`, and behaves accordingly. This separation keeps the control logic clean: the gamepad decides, and the robot obeys.


1. Implement the `control_loop` function
    - Compute the **angle to the goal** and normalize it to the range [-$\pi$, $\pi$].
    - Compute the **distance to the goal** using the Euclidean distance formula.

1. Complete the state machine logic: The state machine consists of four states:

    - **ROTATE_TO_GOAL:**
        - If the angle error is greater than `0.05` radians, rotate the robot with an angular speed proportional to the error (`0.3 * angle_error`). Adjust the proportional coefficient as needed.
        - If the angle error is within the threshold, transition to `MOVE_FORWARD`.

    - **MOVE_FORWARD:**
        - Move the robot forward at a constant speed of `0.15` (adjustable, but the robot's maximum speed is `0.22`).
        - If the distance to the goal is less than `0.15`, transition to `ROTATE_TO_FINAL`.

    - **ROTATE_TO_FINAL:**
        - Compute the final orientation error and normalize it.
        - If the error is greater than `0.05` radians, rotate the robot with a speed proportional to the error (`0.5 * final_angle_error`).
        - If the error is within the threshold, transition to `GOAL_REACHED`.

    - **GOAL_REACHED:**
        - Log a message confirming the goal has been reached.
        - Stop publishing movement commands.

1. Publish velocity commands: Ensure `cmd_vel` messages are published correctly in each state of the state machine.


### **Build and Test the Package**

1. Build the `lab6_nav` package using:
   ```bash
   $ ccbuild --packages-select lab6_nav
   ```

1. Reset the odometry (the robot must be standing still where you want the origin, facing the direction you want to call 0°):
   ```bash
   $ ros2 service call /reset_odometry std_srvs/srv/Trigger
   ```

1. Demo the robot:
   - Run the `move2goal` node and demonstrate the robot moving to the goal location `(-0.61, 0.61)` in meters.
   - Rotate the robot to face `0°`.
   - **Hint:** Most floor and ceiling tiles in the U.S. are 1' by 1' or 2' by 2'. Use this to estimate distances. (1 foot = 30.48 cm).

   <center>
   <iframe width="560" height="315" src="https://www.youtube.com/embed/OXq5pgE4C6M?si=R9m2p0erJwloZ9VT" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
   </center>

1. How to Shut Down or Reboot the Raspberry Pi (Warm Shutdown Recommended)
   
   Before powering off the robot, always perform a **warm shutdown**. Linux continuously writes to the SD card, and cutting power abruptly can corrupt the filesystem, damage ROS logs, or break packages. A clean shutdown flushes all buffers and ensures the SD card remains healthy.

   To shut down safely:

   ```bash
   sudo shutdown now
   ```

   To reboot safely:

   ```bash
   sudo reboot
   ```

   Warm shutdowns are especially important for robots because IMU, odometry, and ROS2 nodes write data frequently. A clean shutdown prevents SD card corruption and keeps the robot stable for the next run.


### 🚚 Deliverables

1. **[15 Points] Complete the `move2goal.py` Script:**
    - Ensure the script is fully functional and implements all required features.
    - Push your code to GitHub and confirm that it has been successfully uploaded. **NOTE:** _If the instructor can't find your code in your repository, you will receive a grade of 0 for the coding part._

1. **[15 Points] Demonstration:**
   - Show the robot successfully navigating to the goal location and orientation in a real-world setup.
   - Although an in‑person demo is preferred, you can also submit a video demo in the course Teams under General > Shared > Demos.

1. **[20 Points] Performance Analysis:**
    - Examine the distance and angle errors printed by `move2goal.py`.
    - Discuss the robot's performance:
        - Can the robot navigate to a farther distance, such as `(-3, 3)`? Why or why not?
        - After the robot reaches the goal, place it back at the start and restart the demo **without** resetting the odometry. What happens, and why? Then repeat with `/reset_odometry`. Does it work as before?
        - Compare the final yaw reported by `/odom` with the real heading you measure with a protractor or tile edges. How large is the error, and where does it come from (wheel slip, gyro drift, goal tolerance)?
        - Suggest improvements to enhance the robot's navigation capabilities.
    - Note 1: This deliverable is worth 20 points, more than the other deliverables. Therefore, a detailed and rigorous analysis is expected. Treat this as the analysis section of your project report.
    - Note 2: Provide quantitative analysis, not qualitative. You don't need to include plots of measured data, but you should provide the measured data for your analysis. For example, instead of saying, "The robot's orientation drifted quite a bit as it traveled almost one meter," you should say, "With its initial orientation of 43.5$^\circ$, the robot gradually drifted to 39.3$^\circ$ after traveling 0.73 meters." For your project, you will need to provide plots for the measured data.

# 🔬 Lab7: Coordinate Frames

## 📌 Objectives
- Students should be able to explain the difference between a fixed **world frame** and the robot's **odometry frame**.
- Students should be able to apply a 2D rotation matrix to convert poses between the two frames.
- Students should be able to write a ROS2 **service server** and a ROS2 **service client** using `std_srvs/srv/Trigger`.
- Students should be able to call the TurtleBot3 `/reset_odometry` service from code.
- Students should be able to debug and troubleshoot coordinate transformation issues on a real robot.

## 📜 Overview

In Lab 6 you reset the odometry from the command line, so every run started at $(0, 0, 0°)$. In real tasks, though, **goals are given in a fixed frame** (a floor map, a maze, a sheet of tiles), and the robot starts wherever someone placed it. This lab connects those two worlds.

We use two frames:

- **{W}, the world frame**: fixed to the floor. Goals are given here, in tile coordinates.
- **{O}, the odometry frame**: attached to the robot's pose at the moment `/reset_odometry` was last called. `/odom` reports the robot in {O}.

```{image} ./figures/Lab7_CoordTransformation.png
:width: 300
:align: center
```

Suppose that at the last reset the robot stood at $(s_x, s_y)$ in {W} with heading $s_\theta$. That pose *is* the origin of {O}, so the rotation of {O} relative to {W} is

$${}^{W}R_O = \begin{bmatrix} \cos s_\theta & -\sin s_\theta \\ \sin s_\theta & \cos s_\theta \end{bmatrix}$$

A point given in {O} is converted to {W} by rotating and then translating:

$$\begin{bmatrix} {}^{W}x \\ {}^{W}y \end{bmatrix} = {}^{W}R_O \begin{bmatrix} {}^{O}x \\ {}^{O}y \end{bmatrix} + \begin{bmatrix} s_x \\ s_y \end{bmatrix}, \qquad {}^{W}\theta = s_\theta + {}^{O}\theta$$

The robot needs the opposite direction: a goal arrives in {W}, but `/odom` is in {O}. Since a rotation matrix is orthogonal, its inverse is its transpose, so

$$\begin{bmatrix} {}^{O}x \\ {}^{O}y \end{bmatrix} = {}^{W}R_O^{\top} \left(\begin{bmatrix} {}^{W}x \\ {}^{W}y \end{bmatrix} - \begin{bmatrix} s_x \\ s_y \end{bmatrix}\right), \qquad {}^{O}\theta = {}^{W}\theta - s_\theta$$

```{image} ./figures/Lab7_Orientation.png
:width: 300
:align: center
```

In this lab the robot drives through a list of waypoints in {W}. When you press the **Y** button on the gamepad, the robot

1. computes where it currently is in {W} (this becomes the new $(s_x, s_y, s_\theta)$),
2. resets its odometry with `/reset_odometry` (so {O} moves to the current pose, with no reboot), and
3. starts driving to the next waypoint.

## 🌱 Pre-Lab: Running Commands Remotely

### Non-Interactive SSH Sessions

Sometimes, we need to execute commands remotely without logging into the remote host via SSH. Here's how you can run commands remotely from your local computer:

1. Run the following command on your master computer:
    ```bash
    $ ssh pi@robotX 'ls -la'
    ```
    Here, X is the number assigned to your robot. This command will display the files and directories in the `pi` user's home directory, allowing us to execute commands on the remote computer without actually logging into it.

2. Try running this command next:
    ```bash
    $ ssh pi@robotX 'echo $ROS_DOMAIN_ID'
    ```
    You may notice that it returns an empty string, even though we have already defined `ROS_DOMAIN_ID` inside the `.bashrc` file. To verify it’s defined correctly, run:
    ```bash
    $ ssh pi@robotX 'cat ~/.bashrc'
    ```
    Look for the line:
    ```sh 
    export ROS_DOMAIN_ID=99
    ```
    It confirms that `ROS_DOMAIN_ID` is defined correctly in the `.bashrc` file.

3. At the beginning of the `.bashrc` file, you will find the following lines:
    ```sh
    # If not running interactively, don't do anything
    case $- in
        *i*) ;;
          *) return;;
    esac
    ```
    This code prevents the `.bashrc` file from executing if the shell is not in interactive mode. Since our `ssh` command runs in non-interactive mode, this code skips the rest of the `.bashrc` file. When you log into the host computer via SSH, the shell is in interactive mode, and all commands are executed normally.

4. Open Visual Studio Code (`VS Code`) and click on the `Extensions` icon on the left sidebar or press `Ctrl+Shift+X`. Type `remote` and select `Remote-SSH`. Install it if it’s not already installed.

5. Open the Command Palette by pressing `Ctrl+Shift+P` or navigating to `View > Command Palette`. Type the first few letters of `Remote-SSH` and select `Remote-SSH: Connect to Host`. Enter `pi@robotX` and hit Enter. Type the password if prompted, though it should be password-free if you’ve set up an SSH key. It may take a couple of minutes to set up the `vscode server` on the remote computer for the first time.

6. Click `Explorer` on the left sidebar, choose `/home/pi` for the `Open Folder` option, and hit OK. You should now see all the files in the home directory. Click on `.bashrc` to open it. Replace the following lines:
    ```sh
    # If not running interactively, don't do anything
    case $- in
        *i*) ;;
          *) return;;
    esac
    ```
    with:
    ```bash
    # If not running interactively, set the following environment variables
    if [[ $- != *i* ]]; then
        source /opt/ros/humble/setup.bash
        source ~/robot_ws/install/setup.bash
        export TURTLEBOT3_MODEL=burger
        export ROS_DOMAIN_ID=98     # TURTLEBOT3
        export LDS_MODEL=LDS-02     # Replace with LDS-03 if using new LIDAR

        return
    fi
    ```
    Ensure that `ROS_DOMAIN_ID=98` is set with your domain ID. Save the file.

7. On a terminal, try:
    ```bash
    $ ssh pi@robotX 'echo $ROS_DOMAIN_ID'
    ```
    It should now return your domain ID.

### Running `robot.launch.py` without SSH into the Robot

Previously, to drive a physical TurtleBot3, we had to log into the remote host using SSH and run `ros2 launch turtlebot3_bringup robot.launch.py`. Here, we will implement a more convenient method to accomplish the same task without logging into the remote computer:

1. On a terminal, run:
    ```bash
    $ ssh pi@robotX 'ros2 launch turtlebot3_bringup robot.launch.py'
    ```
    This command remotely starts the `robot.launch.py` script on the TurtleBot3.

1. To simplify this process, add the following alias to the `.bashrc` file on your `master` computer:
    ```bash
    alias bringup='ssh pi@robotX '\''ros2 launch turtlebot3_bringup robot.launch.py'\'
    ```

1. Apply the changes by sourcing the `.bashrc` file or restarting the terminal. Now, simply run:
    ```bash
    $ bringup
    ```
    This alias will allow you to run the `robot.launch.py` script on your TurtleBot3 without needing to log into the remote computer each time.

1. To verify that the launch file is running correctly, check the active ROS nodes on the `master` computer:
    ```bash
    $ ros2 node list
    ```
    If the expected nodes are running, your setup is correct.

<!--
1. (Optional) If you need to stop the launch file remotely, you can use:
    ```bash
    $ ssh pi@robotX 'pkill -f robot.launch.py'
    ```
    This will terminate the running launch process on the TurtleBot3.
-->

Following these steps will ensure a seamless and efficient workflow for launching ROS2 on your TurtleBot3 without needing manual SSH logins each time.


---

## 💻 Lab Procedure

### **Creating a New ROS2 Package**

1. **Navigate to Your Workspace:**
   ```bash
   cd ~/master_ws/src/ece387_ws
   ```

1. **Create a New ROS2 Package:**
   ```bash
   ros2 pkg create --build-type ament_python --license BSD-3-Clause lab7_tf
   ```

1. **Download the Starter Code:** Download [`move2goal_tf_new.py`](../files/move2goal_tf_new.py), rename it to `move2goal_tf.py`, and save it in `ece387_ws/lab7_tf/lab7_tf/`.

1. **Add Dependencies:** Edit `package.xml` to include:
   ```xml
   <depend>rclpy</depend>
   <depend>geometry_msgs</depend>
   <depend>nav_msgs</depend>
   <depend>std_msgs</depend>
   <depend>std_srvs</depend>
   ```

1. **Modify `setup.py`:** Update the `entry_points` section:
   ```python
   entry_points={
       'console_scripts': [
           'move2goal_tf = lab7_tf.move2goal_tf:main',
       ],
   },
   ```

### **Implementing the Frame Transformations**

Open `move2goal_tf.py` and complete `world_to_odom` and `odom_to_world` using the equations in the overview. Both functions return `(x, y, yaw)`; always wrap yaw with `normalize_angle`.

Test them **before** touching the robot. A quick sanity check is a robot that starts at $(0.61, 0)$ in {W}, facing $90°$ (the $+y$ direction of the world). Then the world point $(0.0, 1.22)$ must come out as $(1.22, 0.61)$ in {O}: 1.22 m straight ahead and 0.61 m to the left. Make sure you can explain why before you move on.

### **Implementing the Service Server and Client**

The robot already offers `/reset_odometry`. In this lab you create your own service, `/restart_goal`, and call both from code.

1. **Create the server and the client** in `__init__`:
   ```python
   # Service SERVER: we offer '/restart_goal' (Trigger); handled by self.restart_callback
   self.restart_srv = self.create_service(Trigger, '/restart_goal', self.restart_callback)

   # Service CLIENT: the robot offers '/reset_odometry' (Trigger)
   self.reset_client = self.create_client(Trigger, '/reset_odometry')
   ```

1. **Complete `restart_callback`.** Follow the three TODOs: compute the new start pose in {W} with `odom_to_world`, call `/reset_odometry` with `call_async`, and advance to the next waypoint.

   ```{important}
   Never call `future.result()` or `spin_until_future_complete` inside a callback of a node that is already spinning, because it will hang. Use `call_async` and `add_done_callback`, as in the starter code.
   ```

1. **Complete `control_loop`.** Convert the current waypoint to {O} with `world_to_odom` on every iteration, then reuse your Lab 6 state machine with those goal values.

1. **Test the service from the command line** before involving the gamepad. Run the node, take control (Button A/B logic from Lab 6), and in another terminal:
   ```bash
   ros2 service call /restart_goal std_srvs/srv/Trigger
   ```
   The response should show the new start pose in the world frame, and the odometry should jump back to zero.

### **Calling the Service from the Gamepad**

1. **Modify `gamepad.py`:** Replace the old pose-reset code (if any) with a Trigger client:
   ```python
   from std_srvs.srv import Trigger
   ```
   ```python
   # in __init__
   self.restart_client = self.create_client(Trigger, '/restart_goal')
   self.prev_y = 0   # remember the previous state of the Y button
   ```

1. **Call the service when Y is pressed.** In `joy_callback`:
   ```python
   # Button 2 (Y): act only on the press (0 -> 1 edge), not while it is held down
   if msg.buttons[2] and not self.prev_y:
       self.send_restart_request()
   self.prev_y = msg.buttons[2]
   ```

1. **Write `send_restart_request`** and a done-callback. Check `service_is_ready()`, call `call_async(Trigger.Request())`, and log `response.success` and `response.message` in the callback.

   ```{note}
   Without the `prev_y` check, the service would be called dozens of times per second for as long as the button is held, because `/joy` is published continuously.
   ```

### **Build and Test the Package**

1. **Build:**
   ```bash
   $ ccbuild --packages-select lab7_tf
   ```

1. **Place the robot** at the start pose: the center of tile $(0.61, 0)$, facing the world $+y$ direction ($90°$). Reset the odometry once:
   ```bash
   $ ros2 service call /reset_odometry std_srvs/srv/Trigger
   ```

1. **Demo the robot**
   - Run `move2goal_tf`. The robot drives to waypoint 0, $(0.00, 1.22)$ facing $0°$.
   - Press **Y**. The robot resets its odometry and drives to waypoint 1, $(1.22, 1.22)$ facing $-90°$.
   - Measure where the robot actually ends up on the floor.

   ```{tip}
   Tape the world axes on the floor (x and y arrows with the origin tile marked). If your robot goes to the wrong place, the first thing to check is the sign of $s_\theta$ and whether you used $R$ or $R^\top$.
   ```

---

### 🚚 Deliverables

1. **[20 Points] Complete `move2goal_tf.py`**
    - Frame transformations, server, client and state machine are working.
    - Push your code to GitHub and confirm that it has been successfully uploaded.
    **NOTE:** _If the instructor can't find your code in your repository, you will receive a grade of 0 for the coding part._

2. **[15 Points] Complete `gamepad.py`**
    - The Y button calls `/restart_goal` once per press.
    - Push your code to GitHub.

3. **[15 Points] Demonstration**
    - The robot reaches both waypoints in the world frame, with one Y press in between and no reboot.

4. **[10 Points] Analysis**
    - Report the measured position error (in cm) at each waypoint.
    - After the Y press, the robot knows its world pose from `odom_to_world`, which is only an estimate. What happens to the error at waypoint 1 compared with waypoint 0? Add a short explanation of how errors accumulate each time you reset and re-estimate.

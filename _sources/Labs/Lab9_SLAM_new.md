# 🔬 Lab9: SLAM


## 📌 Objectives

- Students should be able to explain what SLAM does and how it differs from localization on a known map.
- Students should be able to build and save a map with `slam_toolbox`, and plot it with Python.
- Students should be able to launch the Nav2 navigation stack and explain which nodes provide the map, the `map`→`odom` transform and the velocity commands.
- Students should be able to write a ROS2 action client that sends waypoints to Nav2.
- Students should be able to diagnose a robot that does not reach its goal by inspecting topics, TF and costmaps.


## 📜 Overview

In this project, we will enable our robot to autonomously navigate an unknown maze and build a map of the environment. As in the previous lab, we will use LiDAR to detect the walls of the maze (or obstacles) surrounding the robot. We will be utilizing the Simultaneous Localization and Mapping (SLAM) library provided by ROS2 and TurtleBot3.

SLAM, or Simultaneous Localization and Mapping, is a process used in robotics to enable a robot to build a map of an unknown environment while simultaneously determining its location within that map. It involves combining sensor data, algorithms, and probabilistic methods to perform real-time mapping and localization. SLAM is crucial for autonomous robots to operate effectively in environments where pre-existing maps are not available.

SLAM is one of the fundamental algorithms in robotics and is widely used in applications such as autonomous vehicles, drone navigation, and robotic vacuum cleaners. It enables robots to navigate dynamic and unfamiliar environments without relying on GPS or pre-defined maps, which is essential for many real-world scenarios.

SLAM integrates data from sensors like LiDAR and odometry to construct and update a map while estimating the robot's position. Through statistical methods like Kalman Filters or Particle Filters, SLAM corrects errors in localization and mapping to achieve accurate results. While the underlying mathematics involves advanced topics in statistics and optimization, libraries provided in ROS2 simplify SLAM's implementation, making it accessible for practical applications.

We will use **`slam_toolbox`** in this lab. It is the SLAM package that Nav2 uses by default, it is actively maintained for ROS 2 Jazzy, and it works with the 2D LiDAR on our robots with very little configuration. (Earlier versions of this course used Cartographer. We switched because Cartographer is no longer actively developed.)

### 🧩 Who Does What? (Read This First)

Navigation fails most often because two nodes provide the same thing, or nobody does. Keep this table in mind, because every launch command in this lab turns some of these on and some off:

| Job | `slam_toolbox` (mapping mode) | `map_server` + `AMCL` (saved-map mode) |
|---|---|---|
| Publishes the `/map` topic | `slam_toolbox` (it builds the map) | `map_server` (it loads `map.yaml`) |
| Publishes the `map` → `odom` transform | `slam_toolbox` | `AMCL` |
| Needs an initial pose | No. The map origin is where the robot started. | Yes. You must tell AMCL where the robot is. |

The rest of the Nav2 stack is the same in both modes: planner, controller, costmaps, behavior tree and `/cmd_vel` output.

```{warning}
`ros2 launch turtlebot3_navigation2 navigation2.launch.py` always starts `map_server` **and** `AMCL`, because it is the saved-map launch file. If you start it together with `slam_toolbox`, two nodes publish `/map` and two nodes publish `map` → `odom`. The robot will "know" the wrong map and fail to reach its goals. In mapping mode use `nav2_bringup navigation_launch.py` instead, as shown below.
```

## 🌱 Pre-Lab: ROS2 Client Libraries  

The [ROS2 Intermediate Tutorials](https://docs.ros.org/en/jazzy/Tutorials/Intermediate.html) on `actions`  are a great starting point for learning about ROS2 action servers and clients.  

```{image} ./figures/Lab9_ROS2_ActionTutorials.png  
:width: 800  
:align: center  
```  
<br>  

Complete the following three tutorials. **Important:** Skip **C++** tutorials and focus only on the **Python** tutorials.  

1. **Managing Dependencies with rosdep**  
   - No need to install anything - your computer already has all the required packages set up.

1. **Creating an action**  
   - Make sure you’re working in the `ros2_ws` workspace. Avoid using the `master_ws` workspace for this one. 

1. **Writing an action server and client (Python)**  
   - As instructed at the end of this tutorial, run the action client.  When the feedback appears on the screen, capture a screenshot and upload it to Gradescope.




## 🛠️ Lab Procedures

```{note}
Copy [`burger_nav2_new.yaml`](../files/burger_nav2_new.yaml) to your home directory. It is the stock TurtleBot3 Nav2 parameter file with a smaller `inflation_radius` (0.3 m instead of 0.5 m) and a tighter `xy_goal_tolerance` (0.10 m instead of 0.25 m), both better suited to our narrow maze. The changed lines are marked `ECE387`. Every Nav2 command below uses `params_file:=$HOME/burger_nav2_new.yaml`.
```

### **1. Mapping with `slam_toolbox` in Gazebo**

1. Download the [`maze Gazebo files`](../files/maze.tar.xz). Extract the files and place them in the appropriate directories within `~/master_ws/src/turtlebot3_simulations/turtlebot3_gazebo`. Make sure to merge the new directories with the existing ones, then run `ccbuild`.

1. Start the Gazebo simulation with the maze world:

    ```bash
    ros2 launch turtlebot3_gazebo maze.launch.py
    ```

    ```{image} ./figures/Proj1_GazeboInit.png
    :width: 400
    :align: center
    ```

1. In a new terminal, start `slam_toolbox` in *online asynchronous* mode:

    ```bash
    ros2 launch slam_toolbox online_async_launch.py use_sim_time:=true
    ```

    - `use_sim_time:=true` makes the node follow the Gazebo clock. Forgetting it is the most common reason for "TF timestamp" errors in simulation.
    - "Online" means it works on live data. "Async" means it processes scans as fast as it can instead of one at a time.

1. In a third terminal, open RViz with the Nav2 configuration, which already includes a Map display:

    ```bash
    ros2 launch nav2_bringup rviz_launch.py
    ```

    If the map does not appear, set the Fixed Frame to `map` and add a `Map` display on the `/map` topic.

1. Use the gamepad to drive the robot through the maze:

    ```bash
    ros2 launch lab4_gamepad gamepad.launch.py
    ```

    - Black pixels are obstacles (walls), light gray is free space, and dark gray is unknown.
    - Drive slowly and complete a loop. When the robot returns to a place it has seen before, `slam_toolbox` performs a *loop closure* and corrects accumulated drift. Watch the map snap into alignment.

1. Check the transform tree. In another terminal:

    ```bash
    ros2 run tf2_tools view_frames
    ```

    Open the generated `frames.pdf`. You should see `map → odom → base_footprint → base_link → …`. Who publishes the `map → odom` link? (Use `ros2 topic echo /tf --once` and look at the `frame_id`, or consult the table in the overview.)

1. After mapping the maze, save the map:

    ```bash
    ros2 run nav2_map_server map_saver_cli -f ~/map
    ```

1. Confirm that two files, `map.yaml` and `map.pgm`, have been created in your home directory. View `map.yaml`:

    ```bash
    cat map.yaml
    ```
    Example output:
    ```bash
    image: map.pgm
    mode: trinary
    resolution: 0.05
    origin: [-0.5, -0.7, 0]
    negate: 0
    occupied_thresh: 0.65
    free_thresh: 0.25
    ```
    - `resolution`: each pixel represents 0.05 m × 0.05 m in the real world.
    - `origin`: `[-0.5, -0.7, 0]` means the lower-left corner of the image is at (-0.5 m, -0.7 m) in the map frame.
    - `occupied_thresh`: occupancy values above 0.65 are "occupied".
    - `free_thresh`: occupancy values below 0.25 are "free".

1. Download [`map_plotter.py`](../files/map_plotter.py) to your home directory and make it executable:

   ```bash
   chmod +x map_plotter.py
   ```

1. Verify the file permissions using `ls -l`.

   ```{important}
   If asked about the command to make a file executable only for the owner, you should know the answer for your GR. 😉
   ```

1. Complete the `TODO` section in `map_plotter.py`, then run it:

   ```bash
   ./map_plotter.py
   ```

1. Verify that the map dimensions match the actual maze. Each wall piece is **0.18 meters** long.

### **2. Navigating While Mapping (SLAM + Nav2)**

Now we add Nav2, so the robot can plan paths on the map that `slam_toolbox` is building.

1. **Check the velocity message type first.** Nav2 and the robot must agree on the type of `/cmd_vel`, or the robot silently ignores Nav2. Jazzy's TurtleBot3 packages default to `geometry_msgs/msg/TwistStamped` (`enable_stamped_cmd_vel: true`):

    ```bash
    ros2 topic info /cmd_vel --verbose
    ```
    Every publisher and subscriber listed must show the same type. If your gamepad node publishes `Twist` while Nav2 and the robot use `TwistStamped` (or the reverse), one of them has to change. Ask your instructor which one your class uses.

1. Start the simulation and `slam_toolbox` as in Part 1 (Gazebo world, then `online_async_launch.py use_sim_time:=true`).

1. Start the Nav2 **navigation** stack. This is the planner, controller and costmaps, **without** `map_server` and `AMCL`:

    ```bash
    ros2 launch nav2_bringup navigation_launch.py use_sim_time:=true params_file:=$HOME/burger_nav2_new.yaml
    ```

    ```{important}
    Do **not** use `turtlebot3_navigation2 navigation2.launch.py` here. It also starts `map_server` and `AMCL`, which would compete with `slam_toolbox` (see the table in the overview).
    ```

1. Open RViz:

    ```bash
    ros2 launch nav2_bringup rviz_launch.py
    ```

    Show the `Global Costmap` and `Local Costmap` using the checkboxes in the `Displays` sidebar.

    ```{image} ./figures/Lab9_Nav2CostMap.png
    :width: 400
    :align: center
    ```

1. There is no need for **2D Pose Estimate** in this mode: the map frame starts where the robot started. Use the **Nav2 Goal** tool in RViz to click a goal on the map. The robot should plan a path (the thin line), drive along it, and keep updating the map.

1. If the robot does not move, work through the troubleshooting list at the end of this lab before asking for help.

1. Explore the entire world and create a map. Ensure you have dark gray obstacles.

1. Take a screenshot of the RViz window by right clicking the title bar. Submit the screenshot on Gradescope.

### **3. Autonomous Waypoint Navigation in Gazebo**

1. Create a package named `lab9_slam` with the `BSD-3-Clause` license and dependencies `rclpy`, `geometry_msgs`, `nav2_msgs`, `action_msgs` and `numpy`.

    _Hint: There’s a way to include all dependencies at the time of package creation._

1. Download [`navigate_maze_new.py`](../files/navigate_maze_new.py), rename it `navigate_maze.py`, and save it in the appropriate folder of your package.

1. Update `setup.py` with the entry point `navigate = lab9_slam.navigate_maze:main`.

1. Complete the `TODO` sections:
    - Create the `NavigateToPose` action client for the `navigate_to_pose` action.
    - Send the goal asynchronously and attach `goal_response_callback` to the returned future.
    - Attach `goal_result_callback` to the result future.
    - (Used in Part 4 only) Create the `/initialpose` publisher and publish the initial pose.

    Notice that the node never calls `time.sleep()` or blocks inside a callback. The one-second pause between goals is a one-shot timer. Blocking inside a callback would freeze the node's executor.

1. Build the package: `ccbuild --packages-select lab9_slam`.

1. Start, each in its own terminal: Gazebo (`maze.launch.py`), `slam_toolbox` (`online_async_launch.py use_sim_time:=true`), Nav2 (`navigation_launch.py use_sim_time:=true params_file:=$HOME/burger_nav2_new.yaml`), and RViz (`rviz_launch.py`).

1. Run the waypoint node:

    ```bash
    ros2 run lab9_slam navigate
    ```

    Expected output (timings will differ):
    ```bash
    [INFO] [maze_navigator]: Nav2 server available, starting navigation...
    [INFO] [maze_navigator]: Sending goal 1: (0.5, 0.0)
    [INFO] [maze_navigator]: Goal accepted, waiting for result...
    [INFO] [maze_navigator]: Goal 1 reached!
    ...
    [INFO] [maze_navigator]: Completed navigating the maze!
    ```

    You may see the robot take some time to get the correct orientation at a corner.

### **4. Navigation with a Saved Map (Localization Mode)**

Here we use the map saved in Part 1. `slam_toolbox` is **not** running, `map_server` provides `/map`, and `AMCL` (Adaptive Monte Carlo Localization) provides the `map` → `odom` transform by matching LiDAR scans against the map.

1. Start the simulation:
   ```bash
   ros2 launch turtlebot3_gazebo maze.launch.py
   ```

1. Start Nav2 in saved-map mode. This one launch file starts `map_server`, `AMCL`, the planner/controller and RViz:
    ```bash
    ros2 launch turtlebot3_navigation2 navigation2.launch.py use_sim_time:=true map:=$HOME/map.yaml params_file:=$HOME/burger_nav2_new.yaml
    ```
    You no longer need a manual `static_transform_publisher` or a hand-started `amcl` node: the lifecycle manager in this launch file starts them in the correct order.

1. Tell AMCL where the robot is: use the **2D Pose Estimate** tool in RViz (click the robot's location and drag the arrow to match its heading), **or** let `navigate_maze.py` publish the initial pose by starting it with `--ros-args -p initial_pose:=true`.
   - Watch the green particle cloud. It should shrink to a tight cluster around the robot as it moves.
   - If the particles never converge, the initial pose was wrong. Set it again.

1. Check the transform:
    ```bash
    ros2 run tf2_ros tf2_echo map odom
    ```
    Once AMCL is running, this prints a transform that changes slowly as AMCL corrects odometry drift. Translation and rotation are the *correction* AMCL applies between the map and the odometry frame.

1. Run the waypoint node:
    ```bash
    ros2 run lab9_slam navigate --ros-args -p initial_pose:=true
    ```

1. **Reflect on Differences**: Compare navigation with a saved map to navigating while mapping. Which was faster to reach each goal? Which one depends on a correct initial pose?

### **5. (Optional) Real Robot**

1. **Run heavy nodes on the master, not the Pi.** Only `robot.launch.py` runs on the robot. `slam_toolbox`, Nav2 and RViz run on the master.

1. **Match the clocks.** TF compares timestamps, and a robot clock that is off by even a second breaks navigation. On the robot and on the master, run `date` and compare. If they differ, set the robot's clock from the master (you will be asked for the robot's password):
    ```bash
    ssh -t pi@robotX "sudo date -s '$(date '+%Y-%m-%d %H:%M:%S')'"
    ```
    - If you see `sudo: unable to resolve host robotX`, log on to the robot, run `sudo nano /etc/hosts`, and add the line `127.0.0.1   robotX`.
    - If the time zone differs, run `sudo timedatectl set-timezone America/Denver` on the robot.

1. Start `bringup` on the robot and check the LiDAR:
    ```bash
    ros2 topic hz /scan
    ```
    If `/scan` shows no data on the master, review the QoS note in Lab 8 (the LiDAR publishes `BEST_EFFORT`).

1. Start `slam_toolbox` **without** `use_sim_time`:
    ```bash
    ros2 launch slam_toolbox online_async_launch.py use_sim_time:=false
    ```

1. Start Nav2 and RViz **without** `use_sim_time` (the default is `false`):
    ```bash
    ros2 launch nav2_bringup navigation_launch.py params_file:=$HOME/burger_nav2_new.yaml
    ros2 launch nav2_bringup rviz_launch.py
    ```

1. Click a Nav2 Goal about one meter in front of the robot. Start simple. Then run `ros2 run lab9_slam navigate`.

1. For a saved map on the real robot, repeat Part 4 without `use_sim_time:=true`.

### 🔧 Troubleshooting: The Robot Won't Reach Its Goal

Work through these in order. Each takes a minute.

1. **Is Nav2 actually commanding the robot?**
    `ros2 topic echo /cmd_vel` while a goal is active. No messages: Nav2 is not planning (check the Nav2 terminal for errors). Messages but no motion: type mismatch (`ros2 topic info /cmd_vel --verbose`, `Twist` vs `TwistStamped`) or nothing is listening.
1. **Is there exactly one `/map` publisher and one `map → odom` publisher?**
    `ros2 topic info /map --verbose`. Two publishers means you started both a SLAM node and `map_server`. Stop the one that does not belong to your mode.
1. **Is the TF tree complete and fresh?**
    `ros2 run tf2_tools view_frames`, and `ros2 run tf2_ros tf2_echo map base_footprint`. Errors like "extrapolation into the future" mean a clock mismatch (robot vs master) or a missing `use_sim_time`.
1. **Does the costmap leave room for the robot?**
    In RViz, look at the Global Costmap. If the corridor is entirely colored as obstacle, the path is blocked: reduce `inflation_radius` in the params file.
1. **Is the goal on free space?** A goal inside a wall or an unknown (dark gray) area is rejected or aborted.
1. **Saved-map mode: is the initial pose right?** If the green particles are scattered, set the 2D Pose Estimate again.
1. **Read the Nav2 log.** `Failed to create plan`, `Control loop missed its desired rate`, and `Robot is stuck` each point to a different cause above.

## 🚚 Deliverables

1. **[10 Points] Complete the `map_plotter.py` Script**
    - Ensure the script is fully functional and implements all required features.
    - Push your code to GitHub and confirm that it has been successfully uploaded.
    **NOTE:** _If the instructor can't find your code in your repository, you will receive a grade of 0 for the coding part._

1. **[10 Points] Complete the `navigate_maze.py` Script**
    - Ensure the script is fully functional and implements all required features.
    - Push your code to GitHub and confirm that it has been successfully uploaded.
    **NOTE:** _If the instructor can't find your code in your repository, you will receive a grade of 0 for the coding part._

1. **[10 Points] Submit Screenshots**
    - Submit the two screenshots on Gradescope: the action-client feedback from the pre-lab and the RViz map.

1. **[10 Points] Demonstration**
    - Show the robot successfully navigating all waypoints of the maze in the simulation environment.

1. **[10 Points] Reflection and Analysis**
    - Provide your reflection and analysis on Gradescope. Include (a) the table from the overview filled in for your own words, (b) the comparison from Part 4, and (c) one problem you hit and how the troubleshooting list helped you find it.

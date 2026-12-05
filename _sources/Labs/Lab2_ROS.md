# 🔬 Lab2: ROS

## 📌 Objectives

- Students should be able to configure and verify a ROS2 environment, including understanding how environment variables and workspace setup influence ROS behavior.
- Students should be able to interact with ROS2 command‑line tools, using nodes, topics, services, parameters, and actions to control and observe system behavior.
- Students should be able to visualize ROS computation graphs and system activity, using tools such as rqt_graph and rqt_console to interpret node interactions and debug runtime events.
- Students should be able to record and replay ROS2 data, creating bag files, managing directory structures, and validating recorded sensor or simulation data.

## 📜 ROS Introduction

The Robot Operating System (ROS) is a flexible framework for writing robot software. It is a collection of tools, libraries, and conventions that aim to simplify the task of creating complex and robust robot behavior across a wide variety of robotic platforms. ROS is sometimes called a meta operating system because it performs many functions of an operating system, but it requires a computer's operating system such as Linux.

Why? Because creating truly robust, general-purpose robot software is hard. From the robot's perspective, problems that seem trivial to humans often vary wildly between instances of tasks and environments. Dealing with these variations is so hard that no single individual, laboratory, or institution can hope to do it on their own.

As a result, ROS was built from the ground up to encourage collaborative robotics software development. For example, one laboratory might have experts in mapping indoor environments, and could contribute a world-class system for producing maps. Another group might have experts at using maps to navigate, and yet another group might have discovered a computer vision approach that works well for recognizing small objects in clutter. ROS was designed specifically for groups like these to collaborate and build upon each other's work.

ROS 2 Jazzy Jalisco: <https://docs.ros.org/en/jazzy/>

## 💻 How to Use This Lab

This page **contains the whole lab**. For each topic you will find:

1. 📖 **Official tutorial**: a link to the matching page of the [ROS 2 Jazzy documentation](https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools.html). Open it if you want more detail or pictures. You do **not** need it to finish the lab, and in a few places this lab asks you to do something *different* from the official page. Where the two disagree, **this page wins**.
2. ⌨️ **Do this**: the commands to run, with short explanations.
3. 🧪 **Check yourself**: questions you should be able to answer before moving on.
4. 🎯 **Graded**: marks any step that produces something you submit.

```{image} ./figures/Lab2_ROS_Tutorials.png
:width: 800
:align: center
```

<br>

```{note}
Graded items in this lab: `rqt_graph` screenshot (Step 4), 3-turtle screenshot (Step 5), bag file in `lab2/bag_files` (Step 10). Expect 2–3 hours in total.
```

```{warning}
Do **not** take pictures of your screen with a phone. You will receive a grade of -10 every time you submit one. Use a screenshot (`Print Screen`, or right-click the title bar and choose `Take Screenshot`).
```

```{admonition} Where the text on this page comes from
:class: seealso
The command walk-throughs below are condensed and adapted from the **ROS 2 Documentation, Jazzy: Beginner: CLI tools** tutorials (<https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools.html>), © Open Robotics, which are licensed under the [Creative Commons Attribution 4.0 International license (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). The text was shortened, reorganized and combined with ECE 387 instructions, and the grading requirements are ours. The introductory paragraphs about ROS come from the ROS wiki ([CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)). The turtlesim screenshots on the official pages are not reproduced here.
```

(configuring-environment)=
### 1. Configuring environment

📖 Official tutorial: [Configuring your ROS 2 environment](https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/Configuring-ROS2-Environment.html)

ROS 2 finds its programs and settings through *environment variables*, which a `source` command and your `~/.bashrc` set up. The official page explains how to source the installation yourself. **On our computers this is already done for you, so do not run the install or sourcing commands from the official page.** Instead:

⌨️ **Do this**

1. Open the `.bashrc` file:

    ```bash
    cd
    gedit .bashrc
    ```

1. You should see the following lines at the bottom:

    ```bash
    # Source the ROS 2 Jazzy environment so ros2 commands are available
    source /opt/ros/jazzy/setup.bash

    # Source the student's own workspace if it has been built.
    # "2>/dev/null || true" suppresses the error if it doesn't exist yet.
    source ~/master_ws/install/setup.bash 2>/dev/null || true

    export TURTLEBOT3_MODEL=burger
    export RMW_IMPLEMENTATION=rmw_fastrtps_cpp

    # colcon helpers
    source /usr/share/colcon_cd/function/colcon_cd.sh
    export _colcon_cd_root=/opt/ros/jazzy/
    source /usr/share/colcon_argcomplete/hook/colcon-argcomplete.bash

    # ROS_DOMAIN_ID separates ROS2 traffic between different robot pairs.
    # Each student should set this e.g.: export ROS_DOMAIN_ID=X
    # where X is the robot ID.
    export ROS_DOMAIN_ID=99
    export LDS_MODEL=LDS-02   # Replace with LDS-03 if using new LIDAR
    ```

1. Set `ROS_DOMAIN_ID=X` to the number of your robot (`RobotX`), and `LDS_MODEL` to the LiDAR your robot carries (see [here](../Appendix/RobotSetupJazzy.md#lds-and-turtlebot3-configuration)). Save and exit.

1. Open a **new terminal** and check:

    ```bash
    printenv | grep -i ROS
    ```

    You should see `ROS_DISTRO=jazzy`, your `ROS_DOMAIN_ID`, and more. These variables mean:
    - `ROS_DISTRO`: which ROS release you are using.
    - `ROS_DOMAIN_ID`: ROS 2 nodes with the same ID can talk to each other, nodes with a different ID cannot. We use one ID per robot–master pair so that classmates do not drive each other's robot.

🧪 **Check yourself**: Why is `ROS_DOMAIN_ID` different for every pair? What would happen if two pairs used `0`?

### 2. Using turtlesim, ros2, and rqt

📖 Official tutorial: [Using turtlesim, ros2, and rqt](https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/Introducing-Turtlesim/Introducing-Turtlesim.html)

`turtlesim` is a simple simulator, used to learn the ROS 2 tools. **Do not install `turtlesim` or `rqt`: they are already installed.**

⌨️ **Do this**

1. In terminal 1, start the simulator:

    ```bash
    ros2 run turtlesim turtlesim_node
    ```
    A window with a turtle appears. `ros2 run <package> <executable>` starts one node.

1. In terminal 2, start the keyboard controller, click on its terminal, and drive the turtle with the arrow keys:

    ```bash
    ros2 run turtlesim turtle_teleop_key
    ```

1. In terminal 3, list what is running:

    ```bash
    ros2 node list
    ros2 topic list
    ros2 service list
    ros2 action list
    ```

1. Open `rqt` (`rqt`), then choose *Plugins → Services → Service Caller*, press the refresh button, and select the `/spawn` service. Fill in `x`, `y`, `theta` and a `name`, and press *Call*. A second turtle appears.

🧪 **Check yourself**: Which node publishes the turtle's pose, and which node moves the turtle?

### 3. Understanding nodes

📖 Official tutorial: [Understanding nodes](https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/Understanding-ROS2-Nodes/Understanding-ROS2-Nodes.html)

A *node* is a program that does one job and talks to other nodes over topics, services and actions.

⌨️ **Do this** (with `turtlesim_node` and `turtle_teleop_key` still running)

1. List nodes and ask one about itself:

    ```bash
    ros2 node list
    ros2 node info /turtlesim
    ```
    `node info` lists the topics the node subscribes to and publishes, and its services and actions.

1. **Remap** a node's name when you start it. Stop `turtlesim_node` with `Ctrl+C` and run:

    ```bash
    ros2 run turtlesim turtlesim_node --ros-args --remap __node:=my_turtle
    ```
    Run `ros2 node list` again to see `/my_turtle`.

🧪 **Check yourself**: What does `--ros-args` tell `ros2 run`? Why would you rename a node?

### 4. Understanding topics

📖 Official tutorial: [Understanding topics](https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/Understanding-ROS2-Topics/Understanding-ROS2-Topics.html)

A *topic* is a named channel. Publishers send messages of one type to it, subscribers receive them. Many-to-many, one-way.

⌨️ **Do this**

1. Restart `turtlesim_node` (without the remap) and `turtle_teleop_key`, then open `rqt_graph`:

    ```bash
    rqt_graph
    ```
    Try all the options of the checkboxes at the top of the window. Which settings hide the topics nobody is listening to? Which show the node-to-node view?

1. List topics, with their message types:

    ```bash
    ros2 topic list -t
    ```

1. Watch the data in `/turtle1/cmd_vel` while you drive:

    ```bash
    ros2 topic echo /turtle1/cmd_vel
    ```

1. Get information about the topic and its message type:

    ```bash
    ros2 topic info /turtle1/cmd_vel
    ros2 interface show geometry_msgs/msg/Twist
    ```

1. Publish a message yourself (once, then repeatedly):

    ```bash
    ros2 topic pub --once /turtle1/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 2.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 1.8}}"
    ros2 topic pub --rate 1 /turtle1/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 2.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 1.8}}"
    ```
    (Stop the second with `Ctrl+C`.)

1. Measure how often a topic is published:

    ```bash
    ros2 topic hz /turtle1/pose
    ```

1. 🎯 **Graded:** Recreate the graph shown below in `rqt_graph` and save it as a `.png`. The block locations may differ, but the structure must match. Use the *Save as image* button in the top-right corner. Submit it on Gradescope.

    ```{image} ./figures/Lab2_rqt_graph.png
    :width: 720
    :align: center
    ```

    <br>

🧪 **Check yourself**: What type does `/turtle1/cmd_vel` carry, and what are its two fields? Why does `ros2 topic pub --once` move the turtle only once?

### 5. Understanding services

📖 Official tutorial: [Understanding services](https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/Understanding-ROS2-Services/Understanding-ROS2-Services.html)

A *service* is a request/response call: the client asks, the server answers once. Unlike a topic, it is two-way and not continuous.

⌨️ **Do this**

1. List services with their types and look at one type:

    ```bash
    ros2 service list -t
    ros2 service type /clear
    ros2 interface show turtlesim/srv/Spawn
    ```
    The text above the `---` line is the request, the text below is the response.

1. Call a service. Clear the turtle's trail, then spawn a turtle:

    ```bash
    ros2 service call /clear std_srvs/srv/Empty
    ros2 service call /spawn turtlesim/srv/Spawn "{x: 2, y: 2, theta: 0.2, name: ''}"
    ```
    Leaving `name` empty lets turtlesim choose one (`turtle2`).

1. 🎯 **Graded:** Spawn one more turtle so that **three turtles** are on the screen, with the new ones near the center of the window. Take a screenshot (right-click the title bar → `Take Screenshot`, or the `Print Screen` key) and submit it on Gradescope.

    ```{image} ./figures/Lab2_Spawn3Turtles.png
    :width: 320
    :align: center
    ```

    <br>

🧪 **Check yourself**: What is the difference between a service type's request and response? Which services does `turtlesim_node` offer, and which of them takes no arguments?

### 6. Understanding parameters

📖 Official tutorial: [Understanding parameters](https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/Understanding-ROS2-Parameters/Understanding-ROS2-Parameters.html)

A *parameter* is a configuration value that belongs to a node, such as a color or a speed limit.

⌨️ **Do this**

1. List and read parameters:

    ```bash
    ros2 param list
    ros2 param get /turtlesim background_g
    ```

1. Change them while the node runs (the background changes color immediately):

    ```bash
    ros2 param set /turtlesim background_r 150
    ```

1. Save all of a node's parameters to a file, and load them back when starting a node:

    ```bash
    ros2 param dump /turtlesim > turtlesim.yaml
    ros2 run turtlesim turtlesim_node --ros-args --params-file turtlesim.yaml
    ```
    Open `turtlesim.yaml` and find the values you set.

🧪 **Check yourself**: What is the difference between a parameter and a topic? Why would you save parameters to a YAML file?

### 7. Understanding actions

📖 Official tutorial: [Understanding actions](https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/Understanding-ROS2-Actions/Understanding-ROS2-Actions.html)

An *action* is for long-running goals. The client sends a goal, receives **feedback** while the work is in progress, and gets a **result** at the end. It can also cancel the goal. You will use an action in Lab 9 to send waypoints to Nav2.

⌨️ **Do this**

1. List the actions and look at one:

    ```bash
    ros2 action list -t
    ros2 action info /turtle1/rotate_absolute
    ros2 interface show turtlesim/action/RotateAbsolute
    ```
    The interface has three sections: goal, result and feedback.

1. Send a goal from the command line and watch the feedback:

    ```bash
    ros2 action send_goal /turtle1/rotate_absolute turtlesim/action/RotateAbsolute "{theta: 1.57}" --feedback
    ```

🧪 **Check yourself**: When would you use an action rather than a service?

### 8. Using rqt_console to view logs

📖 Official tutorial: [Using rqt_console to view logs](https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/Using-Rqt-Console/Using-Rqt-Console.html)

Nodes report events at a *log level*: `DEBUG`, `INFO`, `WARN`, `ERROR` and `FATAL`, from least to most severe. `rqt_console` collects and filters them.

⌨️ **Do this**

1. Start the console:

    ```bash
    ros2 run rqt_console rqt_console
    ```

1. Run `turtlesim_node` and make the turtle hit the wall (drive it into an edge). A `WARN` message appears in the console. Use the filter panels to show only warnings and errors.

1. Choose the logger level when you start a node:

    ```bash
    ros2 run turtlesim turtlesim_node --ros-args --log-level WARN
    ```
    Now `INFO` messages from this node are suppressed. You will use `--log-level DEBUG` in later labs to see extra output.

### 9. Launching nodes

📖 Official tutorial: [Launching nodes](https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/Launching-Multiple-Nodes/Launching-Multiple-Nodes.html)

Opening a terminal for every node does not scale. A *launch file* starts and configures many nodes with one command.

⌨️ **Do this**

1. Stop everything (`Ctrl+C` in every terminal) and run:

    ```bash
    ros2 launch turtlesim multisim.launch.py
    ```
    Two turtlesim windows appear, each in its own namespace (`/turtlesim1` and `/turtlesim2`).

1. In another terminal, drive each one separately by remapping the topic:

    ```bash
    ros2 topic pub --once /turtlesim1/turtle1/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 2.0}, angular: {z: 1.8}}"
    ros2 topic pub --once /turtlesim2/turtle1/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 2.0}, angular: {z: -1.8}}"
    ```

1. Look at the launch file (find it with `find /opt/ros/jazzy -name multisim.launch.py`) and read how it starts two nodes. You will write a launch file in Lab 8.

### 10. Recording and playing back data

📖 Official tutorial: [Recording and playing back data](https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/Recording-And-Playing-Back-Data/Recording-And-Playing-Back-Data.html)

`ros2 bag` saves the messages on topics into a *bag* and replays them later. You will use it with real sensor data.

⌨️ **Do this**

1. 🎯 **Graded:** Create a directory called `lab2` inside your local repository, and a directory `bag_files` inside it. The bag must end up **in `lab2/bag_files`**:

    ```bash
    cd ~/master_ws/src/ece387-yourname    # your own repository
    mkdir -p lab2/bag_files
    cd lab2/bag_files
    ```

1. Start `turtlesim_node` and `turtle_teleop_key`. Look at the topics you want to record:

    ```bash
    ros2 topic list
    ```

1. Record two topics into a bag called `subset`, and drive the turtle around for about **10 seconds**. Stop the recording with `Ctrl+C`:

    ```bash
    ros2 bag record -o subset /turtle1/cmd_vel /turtle1/pose
    ```

1. Inspect it:

    ```bash
    ros2 bag info subset
    ```
    Check that the duration is about 10 s, and note the topics and message counts.

1. Play it back. Restart (or clear) turtlesim first so you can see the turtle repeat your path:

    ```bash
    ros2 bag play subset
    ```

1. Push your repository (`git add -A`, `git commit`, `git push`) so that `lab2/bag_files/subset` is on GitHub.

🧪 **Check yourself**: Which of the two recorded topics actually *drives* the turtle during playback? What does that tell you about how to design a replay?

## 🚚 Deliverables

- Go to Gradescope and submit the `Lab2` assignment with:
    1. The `rqt_graph` image (Step 4).
    2. The 3-turtle screenshot (Step 5).
    3. The bag file `subset` pushed to `lab2/bag_files` in your repository (Step 10).

## 📚 Credits

- ROS 2 Documentation, *Beginner: CLI tools* (Jazzy). © Open Robotics. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source: <https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools.html>. Adapted and condensed for ECE 387; changes were made.
- ROS wiki, *Introduction*. Licensed under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Source: <https://wiki.ros.org/ROS/Introduction>.

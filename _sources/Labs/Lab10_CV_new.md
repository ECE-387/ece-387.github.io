# 🔬 Lab10: Computer Vision

## 📌 Objectives

- Students should be able to explain how Histogram of Oriented Gradients (HOG) features describe the shape of an object.
- Students should be able to run a pretrained neural-network object detector (YOLO) and explain what "pretrained" and "confidence" mean.
- Students should be able to measure and compare detector speed on a CPU and on a GPU.
- Students should be able to stream camera images in ROS 2 using `usb_cam` and process them with OpenCV.
- Students should be able to implement a ROS node that detects stop signs in real time and estimates their distance with a pinhole camera model.

## 📜 Overview

### From hand-designed features to learned features

For years, object detectors were built from **hand-designed features**. The best known is the *Histogram of Oriented Gradients* (HOG). Rather than comparing every pixel, HOG groups pixels into small cells, computes the gradient direction of each pixel in the cell, and collects the directions into a histogram weighted by gradient strength. This keeps the shape of an object, reduces the effect of noise, and tolerates small variations. A Support Vector Machine (SVM) is then trained on many labeled examples to tell "object" from "not object".

```{image} ./figures/Lab10_HOG_Features.jpg  
:width: 600  
:align: center  
```  

<br>

```{image} ./figures/Lab10_HOG_Histogram.jpg
:width: 500  
:align: center  
```  

<br>

HOG + SVM works, but you must label your own training images, and the result is only as good as your examples. Modern detectors instead **learn the features** with a convolutional neural network (CNN). **YOLO** ("You Only Look Once") looks at the whole image a single time and predicts bounding boxes, classes and confidences directly. Networks like this are trained once, on millions of labeled images, and then shared. We will use one trained on the COCO dataset, whose 80 classes already include **"stop sign"**. We do not need to train anything.

The heavy part of a CNN is a huge number of multiply-adds, which is exactly what a GPU is built for. In this lab you will measure how much faster the lab computers' NVIDIA GPU is than the CPU.

```{admonition} A note on licenses
:class: note
The `ultralytics` package that provides YOLO is licensed under AGPL-3.0, which is fine for coursework. If you ever ship it in a product, read the license or use a different implementation.
```

## 🌱 Pre-Lab: Seeing HOG Features

1. Create a package named `lab10_cv` with the `BSD-3-Clause` license and dependencies:
    - `rclpy`
    - `cv_bridge`
    - `sensor_msgs`
    - `std_msgs`

    _Hint: There’s a way to include all dependencies at the time of package creation._

1. Download the [`lab10_prelab.tar.xz`](../files/lab10_prelab.tar.xz). Extract the files and move them to `~/master_ws/src/ece387_ws/lab10_cv/test`.

1. Open the Jupyter Notebook file, `lab10_prelab.ipynb` with VS Code.

1. Click `Select Kernel` in the top right corner, choose `Python Environments`, and select `/usr/bin/python3`.

1. Read through the notebook and run each cell with the arrow button.

1. If the following message pops up, choose `Install`

    ```{image} ./figures/Lab10_ipykernel.png
    :width: 450  
    :align: center  
    ```  

    <br>
1. Take a screenshot of the gradient image and submit it on Gradescope.

---

## 🧪 Lab Instructions

### **1. Check Your Tools**

1. Is there a GPU, and does PyTorch see it?

    ```bash
    nvidia-smi
    python3 -c "import torch, ultralytics; print('CUDA available:', torch.cuda.is_available())"
    ```

    `nvidia-smi` lists the GPU, its memory and the processes using it. Keep it open in a terminal: `watch -n 1 nvidia-smi` refreshes every second. If the second command prints `False` or fails with an import error, tell your instructor. The lab still works on the CPU, just slower.

### **2. Try YOLO on Still Images**

1. Create a short script `try_yolo.py` in the `test` directory:

    ```python
    from ultralytics import YOLO

    model = YOLO("yolov8n.pt")   # "n" = nano: the smallest, fastest model
    results = model.predict("test", classes=[11], conf=0.5, save=True)

    for r in results:
        print(r.path, "->", len(r.boxes), "stop sign(s);", f"{r.speed['inference']:.1f} ms")
    ```
    - `classes=[11]`: keep only the COCO class "stop sign".
    - `conf=0.5`: ignore detections the network is less than 50% sure about.
    - `save=True`: writes annotated images to `runs/detect/predict/`.

1. Run it with `python3 try_yolo.py` and look at the saved images. Did it find every stop sign? Were there false detections? Try `conf=0.25` and `conf=0.8`. What changes, and why?

1. Note the `inference` time per image. You will compare it with the ROS node later.

### **3. ROS: Live Camera Streaming**

ROS includes tools for commercial off-the-shelf cameras like the USB camera on your robot. We use the [usb_cam](https://docs.ros.org/en/jazzy/p/usb_cam/) package, which is already installed.

1. SSH into your robot and run:

    ```bash
    ros2 run usb_cam usb_cam_node_exe --ros-args -p video_device:=/dev/video0
    ```

    If it cannot find the `usb_cam` package, install it with `sudo apt install ros-jazzy-usb-cam`. If you get a permission error, run `sudo usermod -aG video $USER` and reboot the robot. Ignore any calibration error messages for now.

1. On your Master PC, run `ros2 topic list`. You should see topics like `/image_raw` and `/camera_info`.

1. Check the bandwidth and rate of the image topic:

    ```bash
    ros2 topic bw /image_raw
    ros2 topic hz /image_raw
    ```

1. View the camera feed:

    ```bash
    ros2 run rqt_image_view rqt_image_view
    ```
    Select `/image_raw`. Wave your hand in front of the camera to check latency.

1. Streaming raw images over WiFi is slow. For development, plug the camera into the **master computer** and run the same `usb_cam_node_exe` command there. Re-check `ros2 topic hz /image_raw`. This is also where the GPU is, so a detector node should run on the master anyway.

### **4. Detect Stop Signs in a ROS Node**

1. Download [`stop_detector_new.py`](../files/stop_detector_new.py), rename it `stop_detector.py`, and place it in your package. Add the entry point `stop_detector = lab10_cv.stop_detector:main` to `setup.py`.

1. Read the file. Then complete the `TODO` sections:
    - Subscribe to `/image_raw`.
    - Create a publisher for `/stop_dist` (`Float32`).
    - In the callback, take each box that `model.predict` returns, compute its width in pixels, publish a distance, and draw a rectangle and label with OpenCV.

    Leave the distance function for Part 5. For now, make the node detect and draw.

1. Build and run:

    ```bash
    ccbuild --packages-select lab10_cv
    ros2 run lab10_cv stop_detector
    ```
    The node logs which device it uses (`cuda` or `cpu`). A window shows the camera image with the stop sign outlined.

1. **GPU vs CPU.** Run the node with debug logging to print the inference time of every frame:

    ```bash
    ros2 run lab10_cv stop_detector --ros-args --log-level debug
    ```
    Then hide the GPU from PyTorch and run it again:

    ```bash
    CUDA_VISIBLE_DEVICES="" ros2 run lab10_cv stop_detector --ros-args --log-level debug
    ```
    Record the typical inference time (ms) and the resulting frames per second for both. Watch `nvidia-smi` during the GPU run. Also try a larger model with `--ros-args -p model:=yolov8s.pt`. Which resources does each use?

    ```{tip}
    The very first frame is slower than the rest because the network is being loaded onto the device. Ignore it in your measurements.
    ```

1. Record your detector in action with OBS Studio.

    ```bash
    sudo apt update
    sudo apt install obs-studio qtwayland5
    ```
    - Run `obs`, then in the _Scenes_ panel click **`+`** and name the scene (e.g., "Stop Sign Detection").
    - In the _Sources_ panel, click **`+`**, choose **Window Capture**, and select the detector window.
    - Click **Start Recording**. Show the sign from different angles, distances and rotations, then **Stop Recording**.
    - Upload the recording to the class Teams channel.

<center>
<iframe width="560" height="315" src="https://www.youtube.com/embed/9eR6FfNGUfo?si=rEm6W9HU0e8J9pK6" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
</center>

### **5. Estimating Distance to a Stop Sign**

In this section, you’ll determine the distance between the stop sign and the camera using its known size.

1. **Calculate the Camera's Focal Length**: Place a stop sign with known width $Y$ at a known distance $Z$ from the camera. The detector reports its width in pixels, $y$. The camera’s focal length (in pixels) is

    $$f = Z \times \frac{y}{Y}$$  

    Print the width `y` from your node to get it.

    ```{image} ./figures/Lab10_CameraModel.png
    :width: 300  
    :align: center  
    ```  

    <br>
1. **Estimate the Distance**: Once you know $f$, the distance follows from the perceived width:

    $$Z = f \times \frac{Y}{y}$$  

1. **Implement `get_distance`**: Set the class variables `FOCAL` and `STOP_WIDTH` (calibrated for YOLO's boxes, which are not the same as the HOG boxes of the old version of this lab) and complete the class method `get_distance`.

1. **Publish the Distance**: Publish a `Float32` on `/stop_dist` for every detection. Verify with `ros2 topic echo /stop_dist` while moving the sign toward and away from the camera. Then record two measurements, at 0.3 m and at 1.0 m, with a tape measure.

### **6. (Optional, +5 points) Compare with HOG**

The previous version of this lab trained a HOG + SVM detector with `dlib` on 19 hand-labeled images. If you want to see the difference first-hand, follow the original [Lab 10](Lab10_CV.md) Parts 1 and 2 and compare, for the same test images, the false positives and misses of the HOG detector with YOLO's.

## 🚚 Deliverables

1. **[15 Points] Complete the `stop_detector.py` Script**
    - Ensure the script is fully functional and implements all required features.
    - Push your code to GitHub and confirm that it has been successfully uploaded.
    **NOTE:** _If the instructor can't find your code in your repository, you will receive a grade of 0 for the coding part._

1. **[10 Points] Submit Screenshots**
    - Submit the screenshot of the gradient image from the pre-lab Jupyter notebook.

1. **[15 Points] Demonstration**
    - Show the `stop_detector` node successfully detecting the stop sign.
    - OBS recording showing real-time detection (upload to Teams), with varied angles and distances and visible bounding boxes.
    - Published distances on `/stop_dist` (verified via `ros2 topic echo`).

1. **[10 Points] Summary**
    - A table with inference time and frames per second for GPU and CPU (and for `yolov8n` vs `yolov8s` if you tried it).
    - Your measured vs. estimated distance at 0.3 m and 1.0 m, and a sentence on where the error comes from.
    - Two or three sentences comparing what HOG does (hand-designed features, you label the data) with what YOLO does (learned features, pretrained).

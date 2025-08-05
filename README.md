# Component Evaluation
Automated image-based inspection tool for evaluating disk components. This system detects pin and disk locations, measures key geometric distances, and generates annotated outputs for further analysis.


## Overview
The project aims to automate the process of evaluating the state of different medical disks. Specifically, it aims to automate the process using Python for computer vision, Labview as the primary control software, a Thorlabs Motor Controller. 

## Hardware Setup
The hardware was setup primarily of the following components
- Disks
- Card Mount
- Keyence Stage
- Thorlabs Motor Controller 
- Test Fixture

### Disk 
Each disk to be evaluated contains a golden pin that allows for thickness detection using laser interferometry.

### Card Mount
A card mount holds a tray of disks to be evaluated by the automation process
<p align="center">
<img src="./img/cardmount.jpg" width="35%">
</p>
<p align="center">
Card Mount
</p>

### Keyence Stage
The Keyence Stage refers to the moving platform controlled by the Thorlabs Motor Controller.  The card mount is placed here.
<p align="center">
<img src="./img/keyence.jpg" width="35%">
</p>
<p align="center">
Card Mount
</p>

### Thorlabs Motor Controller
Used to control the Keyence Stage as needed to evaluate disks
<p align="center">
<img src="./img/thor.jpg" width="35%">
</p>
<p align="center">
Thorlabs Motor Controller
</p>

### Test Fixture
Entire System made by the previous hardware components and a 3D print and camera to ensure consistent images.

<p align="center">
<img src="./img/testf.jpg" width="35%">
</p>
<p align="center">
Test Fixture
</p>

## Software Design

### Overview
As an overall summary, Labview functions as the primary control software that determines how and when to move the Keyence Stage, when to take laser readings, and when to call relevant python scripts to perform computer vision and analysis.

### Software Flow

1. Python based Computer Vision
The core of the project involved performing computer vision at two levels: at the disk detection level and the pin level. Both the disk and the pin are shaped like circles, with this idea we can perform circle detection on corresponding images in order to find the location of each.

**Disk Detection (disk_detect)**

<p align="center">
<img src="./img/diskd.jpg" width="35%">
</p>
<p align="center">
Disk Detection

</p>
- Detects disks using Hough Circle Transform.

    ``` python
    # Apply Hough Circle Transform
    print("Detecting circles...")
    circles = cv2.HoughCircles(canny, cv2.HOUGH_GRADIENT, dp = 1.0, minDist = 20, param1 = 25, param2 = 22, minRadius = (width // 98), maxRadius = (width // 50) )
    ref_point = cv2.HoughCircles(canny, cv2.HOUGH_GRADIENT, dp = 1.0, minDist = 20, param1 = 180, param2 = 27, minRadius = (width // 45), maxRadius = (width // 30) )
    ```
- Calculates motor coordinates for each disk and saves to motor.csv.

    ``` python
    os.makedirs(os.path.join(script_dir,"misc"), exist_ok=True)
    np.savetxt(os.path.join(script_dir,"misc", "pixels.csv"), positions, delimiter=",", header="x,y", comments='', fmt='%f') # *
    ```

**Pin Detection (pin_detect)**
<p align="center">
<img src="./img/pind.jpg" width="35%">
</p>
<p align="center">
Pin Detection
</p>

Works virtually the same as the Disk detection logic

- Detect singular pin using Hough Circle Transform

    ``` python
    # Detect circles using Hough Circle Transform
    circles = cv2.HoughCircles(blur, cv2.HOUGH_GRADIENT, dp=1, minDist=20, param1=50, param2=12, minRadius=11, maxRadius=16)
    ```

2. Data Collection
Labview will go through and evaluate each disk to see if it meets thickness requirements to evaluate the disks. Specifically, it will pass an array to a python function that will go through and compare the keyence reading with the expected value and mark which specific disks passed the evaluation and mark them in an image called final_evaluation.jpg where it will draw a red or green dot on a disk based on failure versus success. 

    ``` python
    def final_evaluation(filename = "disk_image.jpg"):
        # script directory
        script_dir = os.path.dirname(os.path.abspath(__file__))

        # grab positions matrix
        pixels_matrix = np.loadtxt(os.path.join(script_dir, "misc", "pixels.csv"), delimiter=",", skiprows=1)

        # grab evaluation readings
        eval_arr = np.loadtxt(os.path.join(script_dir, "misc","evaluation.csv"), skiprows=1)

        # grab thickness readings
        thickness_arr = np.loadtxt(os.path.join(script_dir, "misc", "readings.csv"), skiprows=1)

        # create image object
        image = cv2.imread(os.path.join(script_dir, "misc", filename))

        font = cv2.FONT_HERSHEY_PLAIN
        font_scale = 1.5
        font_color = (0, 0, 0)
        line_type = 2

        # iterate through evaluation matrix, if 0 -> current disk failed, else disk passed
        for ii, elem in enumerate(thickness_arr):
            # iteration locations
            x = int(pixels_matrix[ii,0])
            y = int(pixels_matrix[ii,1])

            # if(eval_arr[ii] == 0):
            #     # draw a red circle
            #     cv2.circle(image, (x,y), 10, (0, 0, 255), -1)
            #
            # else:
            #     # draw a green circle
            #     cv2.circle(image, (x,y), 10, (0, 255, 0), -1)
            if thickness_arr[ii] > 0:
                cv2.rectangle(image, (x-20, y-20), (x+35, y+5), (255, 255, 255), thickness=cv2.FILLED)
                cv2.putText(image, str(np.round(thickness_arr[ii], 1)), (x-20, y), font, font_scale, font_color, line_type)
        cv2.imwrite(os.path.join(script_dir, "misc", "final_evaluation.jpg"), image)

        return 0
    ```

3. Labview Control
Labview functions as the primary control software of the program

#### 3.1 Python 
Labview performs necessary python function calls when necessary that otherwise wouldn't be possible in LabVIEW such as computer vision.

#### 3.2 Thorlabs Motor Controller
LabVIEW controls and determines how to move the Keyence stage using the Thorlabs Motor Controller and based on detected disk and pin location

#### 3.3 Keyence Reading
Once the stage has been moved over the pin, LabVIEW will command the keyence instrument to take a reading and record that data

#### 3.4 Data Collection
Finally, once we've recorded the data for each pin we'll go through and evaluate each one and save relevant data into a timestamped folder.
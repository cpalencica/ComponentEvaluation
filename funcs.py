import cv2
import numpy as np
import os
import math
import pandas as pd
from datetime import datetime
import shutil

def find_R1_R2(ref_points):
    print(ref_points[0][0])
    # print(ref_points[0][1])

    if(ref_points[0][0][1] < ref_points[0][1][1]):
        return ref_points[0][0], ref_points[0][1]
    else:
        return ref_points[0][1], ref_points[0][0]

def resize(obj):

    # Resize the image to a smaller size
    scale_percent = 80  # percent of original size
    width = int(obj.shape[1] * scale_percent / 100)
    height = int(obj.shape[0] * scale_percent / 100)
    scale = cv2.resize(obj, (width, height), interpolation=cv2.INTER_AREA)

    return scale

def compute_length(distance, ref):
    ratio = distance / ref

    return 1 / ratio


def calc(x1, y1, x2, y2):
    
    dx = x2 - x1
    dy = y2 - y1

    # compute distance
    distance = math.sqrt(dx ** 2 + dy ** 2)


    return distance

def acquire_image(dev, filename = "disk_image.jpg"):
    print("Initializing Camera...")
    cap = cv2.VideoCapture()
    cap.open(dev, cv2.CAP_DSHOW)    


    print("Capturing Image...")
    ret, frame = cap.read()

    if not ret:
        print("Error: Failed to read frame")
    

    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(os.path.join(script_dir, "misc"), exist_ok=True)
    cv2.imwrite(os.path.join(script_dir, "misc", filename), frame)

    cap.release()


def disk_detect(filename = "disk_image.jpg", showImage = 1):
    #  , start_y = 110, end_y = 460, start_x = 25, end_x = 458):

    acquire_image(0, filename)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    image = cv2.imread(os.path.join(script_dir, "misc", filename)) 

    # modify image and get information on size
    print("Processing Image...")
    height, width, channels = image.shape

    # Pre-process disks
    gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray_image, (9, 9), 1.5)  # Apply Gaussian blur to reduce noise
    canny = cv2.Canny(blur,50,120)


    # Apply Hough Circle Transform
    print("Detecting circles...")
    circles = cv2.HoughCircles(canny, cv2.HOUGH_GRADIENT, dp = 1.0, minDist = 20, param1 = 25, param2 = 22, minRadius = (width // 98), maxRadius = (width // 50) )
    ref_point = cv2.HoughCircles(canny, cv2.HOUGH_GRADIENT, dp = 1.0, minDist = 20, param1 = 180, param2 = 27, minRadius = (width // 45), maxRadius = (width // 30) )

    
    positions = []

    # Draw circles and ref circles
    if circles is not None:
        draw_circles = np.round(circles[0, :]).astype("int")
        for (x, y, r) in draw_circles:
            # Draw the circle
            cv2.circle(image, (x, y), r, (0, 255, 0), 2)
            # Draw the center of the circle
            cv2.circle(image, (x, y), 2, (0, 0, 255), 3)

            
    else:
        print("No circles found")

    if ref_point is not None:
        draw_ref = np.round(ref_point[0, :]).astype("int")
        for (x, y, r) in draw_ref:
            # Draw the circle
            cv2.circle(image, (x, y), r, (255, 0, 0), 2)
            # Draw the center of the circle
            cv2.circle(image, (x, y), 2, (0, 0, 255), 3)
    else:
        print("Reference circle not found")

    # get all pixel locations of circle centers
    if circles is not None:
        circles = (circles[0, :])
        for (x, y, r) in circles:
            positions.append([x, y])

    os.makedirs(os.path.join(script_dir,"misc"), exist_ok=True)
    np.savetxt(os.path.join(script_dir,"misc", "pixels.csv"), positions, delimiter=",", header="x,y", comments='', fmt='%f') # *


    # visualize whats happening
    image = resize(image)

    if(showImage == 1):
        cv2.imshow("Detected Circles", image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

    # get ref points
    R1, R2 = find_R1_R2(ref_point)

    # compute motor stage movements
    distance = calc(ref_point[0][0][0], ref_point[0][0][1], ref_point[0][1][0], ref_point[0][1][1])
    ratio = compute_length(distance, 40)
    new_coordinates = [[52 + ((R1[0] - x) * (ratio)), 9 - ((R1[1] - y) * (ratio))] for [x, y] in positions]
    

    # save to csv
    positions_matrix = np.array(new_coordinates)
    positions_matrix = positions_matrix[np.argsort(positions_matrix[:, 0])]
    np.savetxt(os.path.join(script_dir, "misc", "motor.csv"), positions_matrix, delimiter=",", header="x,y", comments='', fmt='%f') # *

    
    return 0


def pin_detect(stage_x, stage_y, filename = "image.jpg", showImage = 1):

    # acquire and load the image
    # acquire_image(1, filename)
    pin_camera = cv2.VideoCapture()
    pin_camera.open(3, cv2.CAP_DSHOW)
    ret, image = pin_camera.read()
    pin_camera.release()

    # image = cv2.imread(os.path.join(r'C:\Users\cpalencia\OneDrive - Werfen\Desktop\polymer\img_proc', filename))
    start_y = 110; end_y = 460; start_x = 25; end_x = 458
    image = image[start_y:end_y, start_x:end_x]
    height, width, _ = image.shape
    center_x = width / 2
    center_y = (height / 2) - 6
    ratio = 0.5 / 166.048

    # Begin converting the cropped image into a BW image (works for disk level)
    gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray_image, (3, 3), 1.5)  # Apply Gaussian blur to reduce noise


    # Detect circles using Hough Circle Transform
    circles = cv2.HoughCircles(blur, cv2.HOUGH_GRADIENT, dp=1, minDist=20, param1=50, param2=12, minRadius=11, maxRadius=16)


    # draw circles 
    if circles is not None:
        rounded = np.round(circles[0, :]).astype("int")
        for (x, y, r) in rounded:
            # Draw the circle
            cv2.circle(image, (x, y), r, (0, 255, 0), 2)
            # Draw the center of the circle
            cv2.circle(image, (x, y), 2, (0, 0, 255), 3)


            
    else:
        print("No circles found")

    # image = resize(image)
    if(showImage == 1):
        cv2.imshow("Detected Circles", image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

    if circles is not None:
        circles = circles[0,:]

        if len(circles) > 1:
            print("Additional circles found")
            return []
        else:
            for (x,y,r) in circles:

                print("radius:", r)

                x_del = center_x - x
                y_del = center_y - y

                x_mm = x_del * ratio
                y_mm = y_del * ratio

                coordinates = [stage_x + x_mm, stage_y - y_mm]

                
                return coordinates
    else:
        print("No circles found")
        return [stage_x, stage_y]   # stay at current location



def disp_picture(dev=1):
    pin_camera = cv2.VideoCapture()
    pin_camera.open(3, cv2.CAP_DSHOW)
    retn, final_img = pin_camera.read()   
    pin_camera.release()

    if not retn:
        print("Failed to grab frame.")
    else:
        # Display the captured image
        cv2.imshow('Captured Image', final_img)

        # Wait for a key press and close the window
        cv2.waitKey(0)  # Wait indefinitely for a key press
        cv2.destroyAllWindows()


    return 0

def save_arrays(readings, evaluation):


    # script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))

    # save arrays to excel files to use afterwards
    readings_arr = np.array(readings)
    readings_arr = readings_arr[-1, :]
    eval_arr = np.array(evaluation)
    eval_arr = eval_arr[-1, :]


    # Save readings array
    np.savetxt(
        os.path.join(script_dir, "misc", "readings.csv"),
        readings_arr,
        header="Keyence Reading (mm)",
        delimiter=',',
        fmt='%.2f',  # Save with two decimal points
        comments=''
    )

    # Reshape eval to a column (if it's 1D) and save
    if eval_arr.ndim == 1:
        eval_arr = eval_arr.reshape(-1, 1)

    np.savetxt(
        os.path.join(script_dir, "misc", "evaluation.csv"),
        eval_arr,
        header="Evaluation",
        delimiter=',',
        fmt='%d',  # Save as integers
        comments=''
    )

    return 0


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


def save_all():
    ''' 
    save data to a folder wherever this script is
    to be saved:
        * disk detection image --> disk_image.jpg
        * final evaluation image --? final_evaluation.jpg
        * excel file with pixels_x, pixels_y, motor_x, motor_y, Keyence Reading, Final Evaluation
    '''
    # script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))

    # base destination directory
    base_destination_dir = os.path.join(script_dir, "data")
                                        
    # source directory
    os.path.join(script_dir, "misc")

    # timestamp new directory
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    destination_dir = os.path.join(base_destination_dir, f"test_{timestamp}")

    # make base destination directory and timestamped directory (if needed)
    os.makedirs(base_destination_dir, exist_ok=True)
    os.makedirs(destination_dir, exist_ok=True)

    # collect all the data
    motor_matrix = np.loadtxt(os.path.join(script_dir, "misc", "motor.csv"), delimiter=",", skiprows=1)
    pixels_matrix = np.loadtxt(os.path.join(script_dir, "misc", "pixels.csv"), delimiter=",", skiprows=1)
    readings_arr = np.loadtxt(os.path.join(script_dir, "misc", "readings.csv"), skiprows=1)
    eval_arr = np.loadtxt(os.path.join(script_dir, "misc", "evaluation.csv"), skiprows=1)

    # combine all the arrays into one object
    combined_data = np.column_stack((motor_matrix, pixels_matrix, readings_arr, eval_arr))
    headers = ["motor_x", "motor_y", "pixels_x", "pixels_y", "Keyence Readings (mm)", "Evaluation"]
    fmt = ["%f", "%f", "%f", "%f", "%f", "%d"]

    # save csv to directory
    output_file = os.path.join(destination_dir, "data.csv")
    np.savetxt(output_file, combined_data, delimiter=",", header=",".join(headers), comments="", fmt = fmt)

    # other items to save
    items = ["disk_image.jpg", "final_evaluation.jpg"]

    for item in items:
        source_item = os.path.join(script_dir, "misc", item)
        destination_item = os.path.join(destination_dir, item)

        if os.path.exists(source_item):  # Check if the item exists in the source
            if os.path.isfile(source_item):
                shutil.copy2(source_item, destination_item)  # Copy file with metadata
            elif os.path.isdir(source_item):
                shutil.copytree(source_item, destination_item)  # Copy directory
        else:
            print(f"Item {source_item} does not exist.")

    
    return 0


if __name__ == "__main__":
    disk_detect("disk_image.jpg")
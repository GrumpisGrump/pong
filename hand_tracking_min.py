import cv2
import mediapipe as mp
import mp.tasks.vision as vision
import time

'''
(Possibly) Useful Tips for Rasp-Pi Setup:
* Run "pip install --user fonttools"
* After running "sudo apt-get install v4l-utils ffmpeg", run "v4l2-ctl --list-devices" on linux instance
'''

''' Constants '''
# Camera
LOGI_CAM_NUM = 1 # As of comment, references external Logitech 860-000441 camera

''' Setup '''
cap = cv2.VideoCapture(LOGI_CAM_NUM)

# Hand Detection
model_path = "/home/zen/Desktop/Projects/py_programs/img_proc/hand_landmarker_model/hand_landmarker.task" # TODO: Change for Rasp-Pi

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode
options = mp.tasks.vision.HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path='/path/to/model.task'),
    running_mode=VisionRunningMode.IMAGE)

# with HandLandmarker.create_from_options(options) as landmarker:
# # TODO: Get landmarker working
''' Hand Tracking '''
while True:
    (is_successful, img_arr) = cap.read() # Inits tuple with success boolean and a 2D ndarray-type var from NumPy

    cv2.imshow("Image", img_arr)
    cv2.waitKey(1)
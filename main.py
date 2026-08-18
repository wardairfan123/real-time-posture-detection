import cv2

from pose_detector import get_landmarks
from posture_checker import PostureChecker
import time 


# Create object of your posture checker
checker = PostureChecker(
    calibration_seconds=5,
    shoulder_tilt_tolerance=0.06,
    head_offset_tolerance=0.12,
    bad_posture_seconds=3,
    alert_cooldown=2
)
alert_display_time = 2      # show alert for 2 seconds
alert_start_time = None

# Window name
WINDOW_NAME = "Posture Detection System"


# Open webcam
cap = cv2.VideoCapture(0) #0 means we r using default webcamera of pur laptop


try:
    if not cap.isOpened():
        print("Could not open webcam")
        exit()

    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL) # creating  window and user can resize it 

    while True:
        success, frame = cap.read() # if will take one picture from webcam and will store it in frame and success will only tell iof the image was captured in TRUE and FALSE  

        if not success:
            print("Failed to read from webcam")
            break

        
        landmarks = get_landmarks(frame) #get landmarks from webcam frame 


        status, alert, reasons = checker.check_posture(landmarks)#check posture using those landmarks, status can be good, bad, no person, calibrating, baseline set, baseline failed etc. alert can be true or false and then reasons will be a list 
        if alert and alert_start_time is None: #if alert is true and alert start time is none means o alert is currently being displayed 
            alert_start_time = time.time() #start alert timer 

        
        print(status, reasons) #print result in terminal

        
        if status == "Calibrating": # Decide text to show on webcam window
            display_text = "Sit straight - Calibrating..."

        elif status == "Baseline Set":
            display_text = "Baseline saved"

        elif status == "Calibration Failed":
            display_text = "Calibration failed - sit straight and press R"

        elif status == "Good":
            display_text = "Good Posture"

        elif status == "Bad":
            display_text = "Bad Posture"

        else:
            display_text = "No person detected"

        # Show status on webcam screen
        cv2.putText(
            frame,
            display_text,
            (30, 50), # 30 pixels from left and 50 pixels from top of the window means poitioning of text 
            cv2.FONT_HERSHEY_SIMPLEX, #font 
            1, #size of font 
            (0, 255, 0), #text colour ie green
            2
        )

        if alert_start_time is not None: #if alert is currently active
            if time.time() - alert_start_time < alert_display_time: #if alert is still active for less than 2 seconds, show alert on webcam window
                cv2.putText(
                    frame,
                    "SIT STRAIGHT!",
                    (30, 100),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1.2,
                    (0, 0, 255),
                    3
                )
            else:
                alert_start_time = None

        
        if reasons: # Show reason if posture is bad or calibration failed
            cv2.putText(
                frame,
                ", ".join(reasons), # all the reason in one line separated by commas 
                (30, 150),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255),
                2 #thickness 
            )

        
        cv2.putText(
            frame,
            "Press R to recalibrate | Press Q or Esc to quit",
            (30, frame.shape[0] - 30), #(x, y) format to 30 pixels from left and from the resolution of that webcam subtract 30 pixels from its height 
            cv2.FONT_HERSHEY_SIMPLEX,     # Show key instructions
            0.6,
            (255, 255, 255), #white 
            2
        )

        
        cv2.imshow(WINDOW_NAME, frame) # his shows the current frame in the window.in every loop it shows a new frame so it looks like live video. 


        key = cv2.waitKey(5) & 0xFF #Pause for a 5 sec and  check if the user pressed a key

        
        if key == 27 or key == ord("q"): #This checks if the user pressed: esc or q 
            print("Closing program...")
            break

        
        if key == ord("r"): # Press r to reset baseline
            checker.reset_baseline()
            print("Baseline reset. Sit straight for calibration again.")

        # Close if user clicks the cross button
        if cv2.getWindowProperty(WINDOW_NAME, cv2.WND_PROP_VISIBLE) < 1: # if the window not visible then means user close it so stop the prog
            print("Window closed by user")
            break


finally:

    cap.release() #stop using the web cam
    cv2.destroyAllWindows() # Close all windows that OpenCV created
    cv2.waitKey(1) #waits for 1ms to close all windows properly to avoid freeing the program
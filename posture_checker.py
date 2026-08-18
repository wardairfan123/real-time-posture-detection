import time 


class PostureChecker:
    def __init__(
        self,
        calibration_seconds=5, # user must sit straight for 5 sec for  baseline calc
        shoulder_tilt_tolerance=0.06, # only 6% deviation is allowed 
        head_offset_tolerance=0.12, #only 12% deviation is allowed 
        bad_posture_seconds=3, # time limit to stay in bad posture befpre alerting 
        alert_cooldown=2  # show one alert and wait for 2 sec befpre the next one 
    ):
        self.calibration_seconds = calibration_seconds
        self.shoulder_tilt_tolerance = shoulder_tilt_tolerance
        self.head_offset_tolerance = head_offset_tolerance
        self.bad_posture_seconds = bad_posture_seconds
        self.alert_cooldown = alert_cooldown

        self.calibration_start_time = None #start time of calibration
        self.calibration_values = [] # list of values during calibertion and their average will be taken to calc baseline after 5 sec 
        self.baseline = None # inittiated with none and leter calculated and stored 

        self.bad_start_time = None # start time of bad posturee 
        self.last_alert_time = 0 # last alert time to avoid multiple alerts concecutuvely 

    def reset_baseline(self):
        self.calibration_start_time = None
        self.calibration_values = []
        self.baseline = None
        self.bad_start_time = None
        self.last_alert_time = 0

    def validate_landmarks(self, landmarks):
      
        #Checks whether the landmark data is in the correct format.

       

        if landmarks is None:
            return False, "No landmarks detected"  # this can  happen if user is not inthe frame or if frame not clear 

        required = ["nose", "left_shoulder", "right_shoulder"]   # we need exactky three landmrks 

        if not all(key in landmarks for key in required):
            return False, "Required landmarks missing"

        for key in required:
            point = landmarks[key]

            if not isinstance(point, tuple) and not isinstance(point, list): # it must be a tuple or list 
                return False, f"{key} must be a tuple or list"

            if len(point) != 2: #must contain x and y coord
                return False, f"{key} must contain x and y coordinates"

            x, y = point

            if not isinstance(x, (int, float)) or not isinstance(y, (int, float)): # must be a num 
                return False, f"{key} coordinates must be numbers"

        return True, "Landmarks are valid"

    def calculate_posture_values(self, landmarks):
        nose_x, nose_y = landmarks["nose"]
        left_x, left_y = landmarks["left_shoulder"]
        right_x, right_y = landmarks["right_shoulder"]

        shoulder_width = abs(right_x - left_x)

        if shoulder_width == 0:  #if widhth is xero then means something is wrong or not detected 
            return None

        
        shoulder_tilt = abs(left_y - right_y) / shoulder_width #how uneven shoulders are if one shpulder is higher or lower and abs makes it +ve 

        
        shoulder_center_x = (left_x + right_x) / 2 #how far the head is from the center of both shoulders
        head_offset = abs(nose_x - shoulder_center_x) / shoulder_width #how far the nose is from the center of the shoulders.
        return {
            "shoulder_tilt": shoulder_tilt,
            "head_offset": head_offset
        }

    def check_posture(self, landmarks):
        

        is_valid, message = self.validate_landmarks(landmarks) # before calc we r checking if landmarks r valid 

        if not is_valid:
            return "Unknown", False, [message]

        values = self.calculate_posture_values(landmarks) #calc posture values 

        if values is None:
            return "Unknown", False, ["Invalid shoulder points"] #if posture values could not be calculated

        current_time = time.time() #xhecking if caliberation is done or not 

        
        if self.baseline is None: #if baseline is not calc yet 
            if self.calibration_start_time is None: # if caliberation not started yet then save the start time 
                self.calibration_start_time = current_time

            self.calibration_values.append(values) #saving caliberated values

            elapsed_time = current_time - self.calibration_start_time # how many sec have passed since caliberation 

            if elapsed_time < self.calibration_seconds:
                return "Calibrating", False, ["Please sit straight for calibration"] #if less than 5 seconds have passed then keep calibrating

            avg_shoulder_tilt = sum(
                v["shoulder_tilt"] for v in self.calibration_values #averaging shoulder tilt  
            ) / len(self.calibration_values)

            avg_head_offset = sum( # averaging head offset 
                v["head_offset"] for v in self.calibration_values
            ) / len(self.calibration_values)

            # Check if the baseline itself looks bad
            if avg_shoulder_tilt > 0.08:
                self.reset_baseline()
                return "Calibration Failed", False, ["Shoulders look tilted. Sit straight and try again"]

            if avg_head_offset > 0.15:
                self.reset_baseline()
                return "Calibration Failed", False, ["Head is not centered. Sit straight and try again"]

            # Check if user moved too much during calibration
            shoulder_values = [v["shoulder_tilt"] for v in self.calibration_values] # making list of all shoulder values 
            head_values = [v["head_offset"] for v in self.calibration_values]

            shoulder_movement = max(shoulder_values) - min(shoulder_values) #how much the shoulder values changed during calibration If difference is large then user moved too much then calibration failed
            head_movement = max(head_values) - min(head_values)

            if shoulder_movement > 0.05 or head_movement > 0.08:
                self.reset_baseline()
                return "Calibration Failed", False, ["Too much movement during calibration. Try again"]

            # If everything is okay, save baseline
            self.baseline = {
                "shoulder_tilt": avg_shoulder_tilt,
                "head_offset": avg_head_offset
            }

            return "Baseline Set", False, ["Baseline posture saved"]
                
        reasons = [] #list of proboems 

        shoulder_tilt_difference = abs( #how much shoukder has tilted from baseline 
            values["shoulder_tilt"] - self.baseline["shoulder_tilt"]
        )

        head_offset_difference = abs( #how much the current head position changed from baseline.
            values["head_offset"] - self.baseline["head_offset"]
        )

        if shoulder_tilt_difference > self.shoulder_tilt_tolerance: #if diff too big 
            reasons.append("Shoulders are tilted")

        if head_offset_difference > self.head_offset_tolerance:
            reasons.append("Head is not centered")

        is_bad = len(reasons) > 0 #checking if there are any reasons 

        
        if is_bad:
            if self.bad_start_time is None: #if bad posture just started, save the time.
                self.bad_start_time = current_time

            bad_duration = current_time - self.bad_start_time #how long posture has been bad.

            if bad_duration >= self.bad_posture_seconds: #if bad posture has continued long enough.
                if current_time - self.last_alert_time >= self.alert_cooldown: #checks if enough time has passed since the last alert.
                    self.last_alert_time = current_time #changing the last alert time 
                    return "Bad", True, reasons #posture is bad, show alert and also give the reasons 

            return "Bad", False, reasons #posture is bad but not long enough for alert yet.

        else:
            self.bad_start_time = None
            return "Good", False, []
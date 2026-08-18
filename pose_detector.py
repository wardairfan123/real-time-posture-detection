import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import time


model_path = "pose_landmarker_lite.task"

base_options = python.BaseOptions(model_asset_path=model_path)

options = vision.PoseLandmarkerOptions(
    base_options=base_options,
    running_mode=vision.RunningMode.VIDEO,
    num_poses=1,
    min_pose_detection_confidence=0.5,
    min_pose_presence_confidence=0.5,
    min_tracking_confidence=0.5
)

detector = vision.PoseLandmarker.create_from_options(options)


def get_landmarks(frame):
    """
    Processes a webcam frame using MediaPipe Pose Landmarker.

    Returns:
    {
        "nose": (x, y),
        "left_shoulder": (x, y),
        "right_shoulder": (x, y)
    }

    If no person is detected, returns None.
    """

    image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=image_rgb)

    timestamp_ms = int(time.time() * 1000)

    results = detector.detect_for_video(mp_image, timestamp_ms)

    if not results.pose_landmarks:
        return None

    h, w, _ = frame.shape

    landmarks = results.pose_landmarks[0]

    nose = landmarks[0]
    left_shoulder = landmarks[11]
    right_shoulder = landmarks[12]

    landmarks_dict = {
        "nose": (int(nose.x * w), int(nose.y * h)),
        "left_shoulder": (int(left_shoulder.x * w), int(left_shoulder.y * h)),
        "right_shoulder": (int(right_shoulder.x * w), int(right_shoulder.y * h))
    }

    points = [
        landmarks_dict["nose"],
        landmarks_dict["left_shoulder"],
        landmarks_dict["right_shoulder"]
    ]

    for point in points:
        cv2.circle(frame, point, 6, (0, 255, 0), -1)

    cv2.line(
        frame,
        landmarks_dict["left_shoulder"],
        landmarks_dict["right_shoulder"],
        (0, 255, 0),
        2
    )

    return landmarks_dict


if __name__ == "__main__":
    cap = cv2.VideoCapture(0)

    while cap.isOpened():
        success, frame = cap.read()

        if not success:
            continue

        landmarks = get_landmarks(frame)

        if landmarks:
            print(landmarks)

        cv2.imshow("Maneha - Pose Detection Test", frame)

        if cv2.waitKey(5) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()
import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

print("Loading AI models...")

pose_options = vision.PoseLandmarkerOptions(
    base_options=mp_python.BaseOptions(model_asset_path='pose_landmarker_lite.task'),
    running_mode=vision.RunningMode.VIDEO,
    num_poses=1,
    min_pose_detection_confidence=0.5
)
pose_landmarker = vision.PoseLandmarker.create_from_options(pose_options)

hand_options = vision.HandLandmarkerOptions(
    base_options=mp_python.BaseOptions(model_asset_path='hand_landmarker.task'),
    running_mode=vision.RunningMode.VIDEO,
    num_hands=2,
    min_hand_detection_confidence=0.5
)
hand_landmarker = vision.HandLandmarker.create_from_options(hand_options)

print("Models loaded! Starting video...")

# --- Body skeleton connections (MediaPipe landmark index pairs) ---
POSE_CONNECTIONS = [
    (11,12),(11,13),(13,15),(12,14),(14,16),          # arms
    (11,23),(12,24),(23,24),                          # torso
    (23,25),(25,27),(24,26),(26,28)                   # legs
]

cap = cv2.VideoCapture('test.mp4')
if not cap.isOpened():
    print("Error: Could not open test.mp4")
    exit()

# --- WINDOW FIX: resizable + capped to a sane size ---
cv2.namedWindow('AstroVision - Step 1', cv2.WINDOW_NORMAL)
cv2.resizeWindow('AstroVision - Step 1', 960, 540)

while cap.isOpened():
    success, image = cap.read()
    if not success:
        print("Video ended.")
        break

    # Guard: VIDEO mode needs strictly positive, increasing timestamps
    timestamp_ms = max(1, int(cap.get(cv2.CAP_PROP_POS_MSEC)))

    rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_image)

    pose_result = pose_landmarker.detect_for_video(mp_image, timestamp_ms)
    hand_result = hand_landmarker.detect_for_video(mp_image, timestamp_ms)

    h, w, _ = image.shape

    # Draw Body skeleton (green lines + dots)
    if pose_result.pose_landmarks:
        lm = pose_result.pose_landmarks[0]          # <-- correct nesting
        for a, b in POSE_CONNECTIONS:
            pa = (int(lm[a].x * w), int(lm[a].y * h))
            pb = (int(lm[b].x * w), int(lm[b].y * h))
            cv2.line(image, pa, pb, (0, 255, 0), 2)
        for l in lm:
            cv2.circle(image, (int(l.x * w), int(l.y * h)), 4, (0, 255, 0), -1)

    # Draw Hands (blue dots)
    if hand_result.hand_landmarks:
        for hand in hand_result.hand_landmarks:
            for l in hand:
                cv2.circle(image, (int(l.x * w), int(l.y * h)), 4, (255, 0, 0), -1)

    # --- Resize only the PREVIEW copy; AI still ran on full-res image ---
    display = cv2.resize(image, (960, 540))
    cv2.imshow('AstroVision - Step 1', display)

    if cv2.waitKey(25) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print("Done!")
import cv2, json, time
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

# ---- Load Models ----
print("Loading AI models...")
pose_lm = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
    base_options=mp_python.BaseOptions(model_asset_path='pose_landmarker_lite.task'),
    running_mode=vision.RunningMode.VIDEO, num_poses=1, min_pose_detection_confidence=0.5))

hand_lm = vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
    base_options=mp_python.BaseOptions(model_asset_path='hand_landmarker.task'),
    running_mode=vision.RunningMode.VIDEO, num_hands=2, min_hand_detection_confidence=0.5))

print("Models loaded! Starting video...")

cap = cv2.VideoCapture('test.mp4')
if not cap.isOpened():
    print("Error: Could not open test.mp4")
    exit()

out = open('telemetry.jsonl', 'w')
frames = 0

def classify(lm):
    """Detects action and checks for protocol violations."""
    Lw, Rw = lm[15], lm[16]          # Left/Right wrist
    Ls, Rs = lm[11], lm[12]          # Shoulders
    Nose = lm[0]                     # Nose
    
    sh_y = (Ls.y + Rs.y) / 2
    dist = ((Lw.x-Rw.x)**2 + (Lw.y-Rw.y)**2) ** 0.5
    
    # 1. Classify Action
    if Lw.y < sh_y and Rw.y < sh_y: action = "REACH_UP"
    elif dist < 0.12: action = "HANDS_TOGETHER"
    elif Lw.y > sh_y or Rw.y > sh_y: action = "OPERATE"
    else: action = "IDLE"
    
    # 2. Check for Protocol Violation (Hands too close to face/visor)
    violation = False
    reason = "NONE"
    
    # Calculate distance from wrists to nose
    dist_L_nose = ((Lw.x - Nose.x)**2 + (Lw.y - Nose.y)**2) ** 0.5
    dist_R_nose = ((Rw.x - Nose.x)**2 + (Rw.y - Nose.y)**2) ** 0.5
    
    if dist_L_nose < 0.2 or dist_R_nose < 0.2:
        violation = True
        reason = "HANDS_NEAR_FACE_VISOR"
        
    return action, violation, reason

# ---- Process Video ----
while cap.isOpened():
    ok, image = cap.read()
    if not ok: break
    
    ts_ms = max(1, int(cap.get(cv2.CAP_PROP_POS_MSEC)))
    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    mimg = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

    p = pose_lm.detect_for_video(mimg, ts_ms)
    h = hand_lm.detect_for_video(mimg, ts_ms)

    if p.pose_landmarks:
        action, violation, reason = classify(p.pose_landmarks[0])
        conf = round(float(p.pose_landmarks[0][15].visibility), 2)
    else:
        action, violation, reason = "NO_PERSON", False, "NONE"
        conf = 0.0
        
    n_hands = len(h.hand_landmarks) if h.hand_landmarks else 0

    # Create the JSON record
    record = {
        "ts_us": int(time.time() * 1_000_000),
        "frame": frames,
        "astro": "CMDR",
        "action": action,
        "hands": n_hands,
        "conf": conf,
        "violation": violation,
        "violation_reason": reason
    }
    
    line = json.dumps(record, separators=(',', ':')) + "\n"
    out.write(line)
    
    # Print to console so you can see it working
    if violation:
        print(f"🚨 FRAME {frames}: VIOLATION - {reason}")
    else:
        print(f"✅ Frame {frames}: {action}")
        
    frames += 1

out.close()
cap.release()
print(f"Done! Saved {frames} frames to telemetry.jsonl")
import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import pyautogui
import numpy as np
import urllib.request
import os

# حمّل النموذج إذا ما موجود
model_path = "hand_landmarker.task"
if not os.path.exists(model_path):
    print("جاري تحميل النموذج...")
    urllib.request.urlretrieve(
        "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task",
        model_path
    )
    print("تم التحميل!")

# إعداد النموذج
base_options = python.BaseOptions(model_asset_path=model_path)
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    num_hands=1
)
detector = vision.HandLandmarker.create_from_options(options)

cap = cv2.VideoCapture(0)
screen_w, screen_h = pyautogui.size()
cam_w, cam_h = 640, 480
pyautogui.FAILSAFE = False

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    result = detector.detect(mp_image)

    if result.hand_landmarks:
        landmarks = result.hand_landmarks[0]

        # ارسم النقاط
        for lm in landmarks:
            cx = int(lm.x * cam_w)
            cy = int(lm.y * cam_h)
            cv2.circle(frame, (cx, cy), 4, (0, 255, 0), -1)

        index = landmarks[8]
        thumb = landmarks[4]

        x = int(index.x * cam_w)
        y = int(index.y * cam_h)

        screen_x = np.interp(x, [0, cam_w], [0, screen_w])
        screen_y = np.interp(y, [0, cam_h], [0, screen_h])

        pyautogui.moveTo(screen_x, screen_y, duration=0.05)
        cv2.circle(frame, (x, y), 10, (255, 0, 0), -1)

        dist = ((thumb.x - index.x)**2 + (thumb.y - index.y)**2) ** 0.5
        if dist < 0.05:
            pyautogui.click()
            cv2.putText(frame, "CLICK!", (50, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

    cv2.imshow("Hand Control", frame)
    if cv2.waitKey(1) == ord('q'):
        break
    
cap.release()
cv2.destroyAllWindows()
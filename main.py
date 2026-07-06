import cv2
import mediapipe as mp
import math
import numpy as np
import comtypes

from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL, GUID
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume, IMMDeviceEnumerator

# FUNGSI HITUNG SUDUT
def calculate_angle(a, b, c):
    radians = (
        math.atan2(c[1] - b[1], c[0] - b[0])
        - math.atan2(a[1] - b[1], a[0] - b[0])
    )

    angle = abs(radians * 180.0 / math.pi)

    if angle > 180:
        angle = 360 - angle

    return angle

# MEDIAPIPE HANDS
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5
)

# PYCAW - KONTROL VOLUME WINDOWS
CLSID_MMDeviceEnumerator = GUID(
    "{BCDE0395-E52F-467C-8E3D-C4579291692E}"
)

deviceEnumerator = comtypes.CoCreateInstance(
    CLSID_MMDeviceEnumerator,
    IMMDeviceEnumerator,
    comtypes.CLSCTX_INPROC_SERVER
)

speakers = deviceEnumerator.GetDefaultAudioEndpoint(0, 1)

interface = speakers.Activate(
    IAudioEndpointVolume._iid_,
    CLSCTX_ALL,
    None
)

volume = cast(interface, POINTER(IAudioEndpointVolume))

# Rentang volume Windows
vol_range = volume.GetVolumeRange()
minVol = vol_range[0]
maxVol = vol_range[1]

volBar = 400
volPer = 0

# KAMERA
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Kamera tidak dapat dibuka!")
    exit()

# LOOP UTAMA
while True:

    success, frame = cap.read()

    if not success:
        print("Gagal membaca frame")
        break

    frame = cv2.flip(frame, 1)

    h, w, _ = frame.shape

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    results = hands.process(rgb)

    if results.multi_hand_landmarks:

        for hand_landmarks in results.multi_hand_landmarks:

            lm = hand_landmarks.landmark
            # Telunjuk
            p5 = (
                int(lm[5].x * w),
                int(lm[5].y * h)
            )

            p6 = (
                int(lm[6].x * w),
                int(lm[6].y * h)
            )

            p8 = (
                int(lm[8].x * w),
                int(lm[8].y * h)
            )

            # Hitung sudut telunjuk
            index_angle = calculate_angle(p5, p6, p8)

            # Cetak ke terminal
            print(f"Sudut Telunjuk: {index_angle:.2f}")

            # Tampilkan di layar
            cv2.putText(
                frame,
                f"Sudut Telunjuk: {int(index_angle)} derajat",
                (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 0),
                2
            )

            # Ibu jari (4)
            x1 = int(lm[4].x * w)
            y1 = int(lm[4].y * h)

            # Telunjuk (8)
            x2 = int(lm[8].x * w)
            y2 = int(lm[8].y * h)

            # Jarak antar titik
            distance = math.hypot(x2 - x1, y2 - y1)

            # Konversi ke volume (%)
            volPer = np.interp(
                distance,
                [20, 150],
                [0, 100]
            )

            # Bar tampilan
            volBar = np.interp(
                distance,
                [20, 150],
                [400, 150]
            )

            # Set volume Windows berdasarkan persentase
            volume.SetMasterVolumeLevelScalar(
                volPer / 100,
                None
            )
            # Deteksi Kelingking Lurus
            pinky_tip = lm[20]
            pinky_dip = lm[19]
            pinky_pip = lm[18]

            pinky_up = (
                pinky_tip.y < pinky_dip.y
                and pinky_tip.y < pinky_pip.y
            )

            if pinky_up:

                volume.SetMasterVolumeLevelScalar(0, None)

                volPer = 0
                volBar = 400

            else:

                volume.SetMasterVolumeLevelScalar(
                volPer / 100,
                None
            )

            # Visualisasi titik
            cv2.circle(
                frame,
                (x1, y1),
                8,
                (255, 0, 255),
                cv2.FILLED
            )

            cv2.circle(
                frame,
                (x2, y2),
                8,
                (255, 0, 255),
                cv2.FILLED
            )

            cv2.line(
                frame,
                (x1, y1),
                (x2, y2),
                (255, 0, 255),
                3
            )

            cx = (x1 + x2) // 2
            cy = (y1 + y2) // 2

            if distance < 30:
                cv2.circle(
                    frame,
                    (cx, cy),
                    10,
                    (0, 255, 0),
                    cv2.FILLED
                )

            mp_drawing.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

    # TAMPILAN VOLUME
    cv2.putText(
        frame,
        "PROJECT: es kopi lemon",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 255),
        2
    )

    cv2.rectangle(
        frame,
        (50, 150),
        (85, 400),
        (0, 255, 0),
        3
    )

    cv2.rectangle(
        frame,
        (50, int(volBar)),
        (85, 400),
        (0, 255, 0),
        cv2.FILLED
    )

    cv2.putText(
        frame,
        f"{int(volPer)} %",
        (40, 440),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        3
    )

    cv2.imshow(
        "es matcha latte - Hand Gesture Interface",
        frame
    )

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
hands.close()
cv2.destroyAllWindows()
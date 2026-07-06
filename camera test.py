import cv2

for i in range(5):
    cap = cv2.VideoCapture(i)
    print(f"Camera {i}: {cap.isOpened()}")
    cap.release()
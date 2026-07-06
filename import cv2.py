import cv2 
# Mengakses webcam bawaan (0) 
cap = cv2.VideoCapture(0) 
while cap.isOpened(): 
    success, frame = cap.read() 
    if not success: 
        break 

    frame = cv2.flip(frame, 1) # Mirroring gambar 
    cv2.imshow('Kamera AI', frame) 
    # Tekan 'q' untuk keluar 
    if cv2.waitKey(1) & 0xFF == ord('q'): 
        break
cap.release() 
cv2.destroyAllWindows() 
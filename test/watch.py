import cv2

cap = cv2.VideoCapture()

cap.open(2, cv2.CAP_DSHOW)



while(True):
    ret, image = cap.read()

    cv2.imshow('frame', image)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break


cap.release()
cv2.destroyAllWindows()


import cv2
import prj_info
import sys
sys.path.append(prj_info.module_path)

import sj_image_process
camera_index = 2

cap = cv2.VideoCapture(camera_index)

cap.set(cv2.CAP_PROP_FPS, 30)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

fourcc = cv2.VideoWriter_fourcc(*"XVID")
cap.set(cv2.CAP_PROP_FOURCC, fourcc)

print(sj_image_process.show_camera_spec(cap))

videoWriter = cv2.VideoWriter(filename = "/Users/clmn/Documents/abc.avi",
                                  fourcc = fourcc,
                                  fps = 30,
                                  frameSize = (640, 480),
                                  isColor = True)


write_frameCount = 0
while True:
    ret, frame = cap.read()

    if ret == True:
        cv2.imshow("title", frame)
        videoWriter.write(frame)
        cv2.waitKey(1)

    write_frameCount += 1

    if write_frameCount == 300:
        break

            
    


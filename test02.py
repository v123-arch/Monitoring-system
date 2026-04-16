# import cv2
# import torch
#
# # 加载模型
# model = torch.hub.load('D:/my_program/yolov5', 'yolov5s', source='local', pretrained=True)
# model.conf = 0.5
#
# # 打开摄像头
# cap = cv2.VideoCapture(0)
# def yolo_detections(frame):
#     results = model(frame)
#     detections = []
#     for *xyxy, conf, cls in results.xyxy[0]:
#         if int(cls) == 0:
#             x1, y1, x2, y2 = map(int, xyxy)
#             detections.append({"id": None, "bbox": (x1, y1, x2, y2)})
#     return detections
#
#
# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break
#
#     # 检测
#     detections = yolo_detections(frame)
#
#     # 直接在画面上画框（今天不做PersonManager）
#     for det in detections:
#         x1, y1, x2, y2 = det["bbox"]
#         cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 0, 0), 2)
#
#     # 显示
#     cv2.imshow('Camera', frame)
#     if cv2.waitKey(1) == 27:  # ESC退出
#         break
#
# cap.release()
# cv2.destroyAllWindows()

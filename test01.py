import torch
import cv2

# 加载模型（本地）
model = torch.hub.load(
    repo_or_dir='yolov5',
    model='custom',
    path='yolov5s.pt',
    source='local'
)

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    results = model(frame)

    # YOLO自带画框
    annotated = results.render()[0]

    cv2.imshow("YOLO Test", annotated)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
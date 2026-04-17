# import cv2
# import torch
# import numpy as np
# from collections import defaultdict
#
# model = torch.hub.load(
#     'D:/my_program/yolov5',
#     'yolov5s',
#     source='local',
#     pretrained=True
# )
#
# model.conf = 0.5  # 置信度阈值
#
#
# class Person:
#     def __init__(self, pid, frame_id, bbox):
#         self.id = pid
#         self.stay_time = 0
#         self.last_seen = frame_id
#         self.alarmed = False
#         self.bbox = bbox
#
#     def update(self, frame_id, bbox):
#         self.stay_time += 1
#         self.last_seen = frame_id
#         self.bbox = bbox
#
#     def disappeared(self, frame_id, fade_threshold=2):
#         return frame_id - self.last_seen > fade_threshold
#
#     def need_alarm(self, alarm_threshold=30):  # 改为30帧，约1秒
#         return self.stay_time > alarm_threshold and not self.alarmed
#
#
# class PersonManager:
#     def __init__(self):
#         self.persons = {}
#         self.next_id = 0
#
#     def calculate_iou(self, box1, box2):
#         """计算两个边界框的IoU"""
#         x1_min, y1_min, x1_max, y1_max = box1
#         x2_min, y2_min, x2_max, y2_max = box2
#
#         intersect_xmin = max(x1_min, x2_min)
#         intersect_ymin = max(y1_min, y2_min)
#         intersect_xmax = min(x1_max, x2_max)
#         intersect_ymax = min(y1_max, y2_max)
#
#         intersect_area = max(0, intersect_xmax - intersect_xmin) * max(0, intersect_ymax - intersect_ymin)
#
#         box1_area = (x1_max - x1_min) * (y1_max - y1_min)
#         box2_area = (x2_max - x2_min) * (y2_max - y2_min)
#
#         union_area = box1_area + box2_area - intersect_area
#
#         if union_area == 0:
#             return 0
#
#         return intersect_area / union_area
#
#     def match_detections(self, detections):
#         """简单的IoU匹配来跟踪目标"""
#         matched = []
#         unmatched_dets = list(range(len(detections)))
#
#         # 为每个现有的person寻找最佳匹配
#         for pid, person in self.persons.items():
#             best_iou = 0
#             best_idx = -1
#
#             for idx in unmatched_dets:
#                 iou = self.calculate_iou(person.bbox, detections[idx]["bbox"])
#                 if iou > best_iou:
#                     best_iou = iou
#                     best_idx = idx
#
#             # IoU阈值设为0.3
#             if best_iou > 0.3 and best_idx != -1:
#                 matched.append((pid, best_idx))
#                 unmatched_dets.remove(best_idx)
#
#         # 为匹配的检测分配ID
#         for pid, det_idx in matched:
#             detections[det_idx]["id"] = pid
#
#         # 为新检测分配新ID
#         for idx in unmatched_dets:
#             detections[idx]["id"] = self.next_id
#             self.next_id += 1
#
#         return detections
#
#     def person_manager_update(self, frame_id, detections, frame):
#         # 匹配检测结果和现有人员
#         detections = self.match_detections(detections)
#
#         del_list = []
#         updated_ids = []
#
#         # 更新或创建人员
#         for det in detections:
#             pid = det["id"]
#             bbox = det["bbox"]
#             updated_ids.append(pid)
#
#             if pid in self.persons:
#                 self.persons[pid].update(frame_id, bbox)
#             else:
#                 self.persons[pid] = Person(pid, frame_id, bbox)
#
#             # 绘制边界框
#             self.draw(frame, pid)
#
#         # 检查消失和报警
#         for pid in list(self.persons.keys()):
#             if pid not in updated_ids:
#                 # 判断是否在规定时间内离开
#                 if self.persons[pid].disappeared(frame_id, fade_threshold=10):
#                     del_list.append(pid)
#                 else:
#                     # 仍然绘制最后的位置
#                     self.draw(frame, pid)
#
#             # 判断是否超时停留
#             if pid in self.persons and self.persons[pid].need_alarm():
#                 self.write_alarm_log(pid, frame_id)
#
#         # 删除离开的人
#         for pid in del_list:
#             del self.persons[pid]
#
#     def write_alarm_log(self, pid, frame_id):
#         with open("log.txt", "a") as f:
#             f.write(f"Person {pid} is alarmed at frame {frame_id}\n")
#             self.persons[pid].alarmed = True
#
#     def draw(self, frame, pid):
#         """画框和标注"""
#         if pid not in self.persons:
#             return
#
#         x1, y1, x2, y2 = self.persons[pid].bbox
#
#         if not self.persons[pid].alarmed:
#             color = (255, 0, 0)  # 蓝色
#             text_color = (0, 255, 0)  # 绿色
#             text = f"ID: {pid} Time: {self.persons[pid].stay_time}"
#         else:
#             color = (0, 0, 255)  # 红色
#             text_color = (0, 0, 255)  # 红色
#             text = f"ID: {pid} Time: {self.persons[pid].stay_time} ALARM!"
#
#         cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
#         cv2.putText(
#             frame,
#             text,
#             (x1, y1 - 10),
#             cv2.FONT_HERSHEY_SIMPLEX,
#             0.5,
#             text_color,
#             1
#         )
#
#
# def yolo_detections(frame):
#     results = model(frame)
#     detections = []
#
#     for *xyxy, conf, cls in results.xyxy[0]:
#         if int(cls) == 0:  # 0 = person
#             x1, y1, x2, y2 = map(int, xyxy)
#             detections.append({
#                 "id": None,
#                 "bbox": (x1, y1, x2, y2),
#                 "conf": float(conf)
#             })
#
#     return detections
#
#
# def main():
#     manager = PersonManager()
#     frame_id = 0
#
#     # 打开摄像头
#     cap = cv2.VideoCapture(0)
#     if not cap.isOpened():
#         print("无法打开视频")
#         exit()
#
#     print("按 ESC 退出, 按 P 暂停")
#
#     while True:
#         frame_id += 1
#
#         ret, frame = cap.read()
#         if not ret:
#             break
#
#         # 显示帧信息
#         cv2.putText(
#             frame,
#             f"Frame: {frame_id}",
#             (10, 30),
#             cv2.FONT_HERSHEY_SIMPLEX,
#             0.7,
#             (0, 255, 0),
#             2
#         )
#
#         # 显示人数
#         cv2.putText(
#             frame,
#             f"People: {len(manager.persons)}",
#             (10, 60),
#             cv2.FONT_HERSHEY_SIMPLEX,
#             0.7,
#             (0, 255, 0),
#             2
#         )
#
#         # YOLO检测
#         detections = yolo_detections(frame)
#
#         # 更新人员信息
#         manager.person_manager_update(frame_id, detections, frame)
#
#         # 显示画面
#         cv2.imshow("Campus Monitor", frame)
#
#         # 键盘控制
#         key = cv2.waitKey(30) & 0xFF
#         if key == 27:  # ESC
#             break
#         elif key == ord('p') or key == ord('P'):
#             cv2.waitKey(-1)
#
#     cap.release()
#     cv2.destroyAllWindows()
#
#
# if __name__ == '__main__':
#     main()
import cv2
import torch

#source='local' 从本地加载
model = torch.hub.load(
    'D:/my_program/yolov5',
    'yolov5s',
    source='local',
    pretrained=True
)

# 设置置信度
model.conf = 0.5  # 置信度阈值

person_id = 0

class Person:
    def __init__(self, pid, frame_id, bbox):
        self.id = pid
        self.stay_time = 0
        self.last_seen = frame_id
        self.alarmed = False
        self.bbox = bbox

    def update(self, frame_id, bbox):
        self.stay_time += 1
        self.last_seen = frame_id
        self.bbox = bbox

    def disappeared(self, frame_id, fade_threshold= 3):
        return frame_id - self.last_seen > fade_threshold

    def need_alarm(self, alarm_threshold = 60):
        return self.stay_time > alarm_threshold and not self.alarmed
    # 画框和标注
    def draw(self, frame):
        # print("DRAW CALLED for", pid)
        x1, y1, x2, y2 = self.bbox
        if not self.alarmed:
            cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 0, 0), 2)
            cv2.putText(
                frame,
                f"ID: {self.id} stay_time{self.stay_time}",
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )
        else:
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
            cv2.putText(
                frame,
                f"ID: {self.id} stay_time{self.stay_time} alarmed",
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255),
                2
            )



class PersonManager:
    def __init__(self):
        self.persons = {}
        self.next_id = 0

    def person_manager_update(self, frame_id, detections):
        del_list = []
        # 如果不是新人，更新时间
        for det in detections:
            pid = det["id"]
            bbox = det["bbox"]
            if pid in self.persons:
                self.persons[pid].update(frame_id, bbox)

            # 如果是新人，建档
            else:
                self.persons[pid] = Person(pid, frame_id, bbox)

        # 遍历每个人的停留时间
        for pid in list(self.persons.keys()):
            # 判断是否在规定时间内离开
            if self.persons[pid].disappeared(frame_id):
                del_list.append(pid)
            else:
                # 判断是否超时停留，并报警写入日志
                if self.persons[pid].need_alarm():
                    self.write_alarm_log(pid, frame_id)

        # 删除离开的人
        for i in del_list:
            del self.persons[i]

    def write_alarm_log(self, pid, frame_id):
        with open("log.txt", "a") as f:
            f.write(f"Person{pid} is alarmed at {frame_id}\n")
            self.persons[pid].alarmed = True

    def draw_all(self, frame):
        for pid in list(self.persons.keys()):
            self.persons[pid].draw(frame)



def yolo_detections(frame):
    results = model(frame)
    detections = []

    for *xyxy, conf, cls in results.xyxy[0]:
        if int(cls) == 0:  # 0 = person
            x1, y1, x2, y2 = map(int, xyxy)        #把xyxy里面每一个数转成int
            detections.append({
                "id": None,   # 先空着
                "bbox": (x1, y1, x2, y2)
            })

    return detections

def calc_iou(box1, box2):
    x1, y1, x2, y2 = box1
    xb1, yb1, xb2, yb2 = box2
    mid_x1 = max(x1, xb1)
    mid_x2 = min(x2, xb2)
    mid_y1 = max(y1, yb1)
    mid_y2 = min(y2, yb2)
    if mid_x1 > mid_x2 or mid_y1 > mid_y2:
        return 0.0

    inter_area = (mid_x2 - mid_x1) * (mid_y2 - mid_y1)
    total_area = (xb2 - xb1) * (yb2 - yb1) + (x2 - x1) * (y2 - y1) - inter_area
    return inter_area / total_area

def match_persons(detections, manager, iou_threshold = 0.5):
    #如果当前帧没有人存在，跳过
    if not detections:
        return detections

    #如果之前都没有出现过人，则当前帧都是新人
    if not manager.persons:
        for i in range(len(detections)):
            detections[i]['id'] = manager.next_id
            manager.next_id += 1
        return detections

    condidates = []        #[iou, det_idx, pid]
    for det_idx, det in enumerate(detections):
        for pid, person in manager.persons.items():
            iou = calc_iou(person.bbox, det["bbox"])
            if iou > iou_threshold:
                condidates.append((iou, det_idx, pid))

    condidates.sort(reverse=True)
    used_det_ids = set()
    used_pids = set()
    matched_pair = []
    for iou, det_idx, pid in condidates:
        if det_idx not in used_det_ids and pid not in used_pids:
            matched_pair.append((det_idx, pid))
            used_det_ids.add(det_idx)
            used_pids.add(pid)

    for det_idx, pid in matched_pair:
        detections[det_idx]["id"] = pid

    for i in range(len(detections)):
        if i not in used_det_ids:
            detections[i]['id'] = manager.next_id
            manager.next_id += 1

    return detections

# def distance(bbox1, bbox2):
#     x1, y1, x2, y2 = bbox1
#     xb1, yb1, xb2, yb2 = bbox2
#     mid_curr_x = (x1 + x2) / 2
#     mid_curr_y = (y1 + y2) / 2
#     mid_prev_x = (xb1 + xb2) / 2
#     mid_prev_y = (yb1 + yb2) / 2
#     return ((mid_curr_x - mid_prev_x) ** 2 + (mid_curr_y - mid_prev_y) ** 2) ** 0.5
#
# def match_persons(manager,prev_detections, current_detections, dist_threshold = 80):
#     used_ids = set()
#
#     if not prev_detections:
#         for det in current_detections:
#             det["id"] = manager.get_new_id()
#         return current_detections
#
#     for curr_det in current_detections:
#         curr_bbox = curr_det["bbox"]
#         best_id = None
#         best_distance = float("inf")
#
#         for prev_det in prev_detections:
#             prev_bbox = prev_det["bbox"]
#             prev_id = prev_det["id"]
#             if prev_id in used_ids:
#                 continue
#
#             curr_prev_dis = distance(curr_bbox, prev_bbox)
#             if curr_prev_dis < best_distance:
#                 best_distance = curr_prev_dis
#                 best_id = prev_id
#         print(best_distance)
#         if best_distance < dist_threshold and best_id is not None:
#             curr_det["id"] = best_id
#             used_ids.add(best_id)
#         else:                               #新人
#             curr_det["id"] = manager.get_new_id()
#
#
#     return current_detections



def main():

    manager = PersonManager()

    #记录第几帧
    frame_id = 0

    #打开摄像头
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("无法打开视频")
        exit()



    #循环监控
    while True:
        frame_id += 1

        #读取画面
        ret, frame = cap.read()
        if not ret:
            break

        #显示帧
        cv2.putText(
            frame,
            f"frame.id:{frame_id}",
            (10, 20),                     #文字左下角坐标
            cv2.FONT_HERSHEY_SIMPLEX,          #文字字体
            0.7,                      #字体缩放系数
            (0, 255, 0),                 #BRG
            2                         #粗细
        )

        detections = yolo_detections(frame)
        detections = match_persons(detections, manager)


        # 更新人员信息
        manager.person_manager_update(frame_id, detections)
        manager.draw_all(frame)

        # 显示画面
        cv2.imshow("Campus Monitor", frame)

        # 每隔30ms接收一次键盘输入的值，esc退出
        key = cv2.waitKey(30) & 0xFF
        if key == 27:  # ESC
            break
        elif key == ord('p'):
            cv2.waitKey(-1)

    #释放
    cap.release()
    cv2.destroyAllWindows()


if __name__ == '__main__':
    main()


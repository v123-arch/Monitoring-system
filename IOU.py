# def iou(box1, box2):
#     x1, y1, x2, y2 = box1
#     xb1, yb1, xb2, yb2 = box2
#     mid_x1 = max(x1, xb1)
#     mid_x2 = min(x2, xb2)
#     mid_y1 = max(y1, yb1)
#     mid_y2 = min(y2, yb2)
#     if mid_x1 > mid_x2 or mid_y1 > mid_y2:
#         return 0.0
#
#     inter_area = (mid_x2 - mid_x1) * (mid_y2 - mid_y1)
#     total_area = (xb2 - xb1) * (yb2 - yb1) + (x2 - x1) * (y2 - y1) - inter_area
#     return inter_area / total_area
#
# box1 = (100, 100, 200, 200)  # 第一个框
# box2 = (150, 150, 250, 250)  # 第二个框（重叠）
#
# print(f"IOU: {iou(box1, box2):.2f}")  # 应该输出约0.14

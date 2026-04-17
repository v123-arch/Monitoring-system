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
#

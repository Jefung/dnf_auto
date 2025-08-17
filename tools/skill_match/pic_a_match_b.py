import cv2
import numpy as np

from auto_easy.utils import timeit_decorator


@timeit_decorator
def match_and_draw_box_with_scale(image_path_a, image_path_b):
    # 读取图片A和图片B
    img_a = cv2.imread(image_path_a)
    img_b = cv2.imread(image_path_b)

    best_match_score = 0
    best_scale = 1
    best_locations = []
    # 在0.8到1.2之间尝试不同缩放比例（步长可以根据精度需求调整，这里设为0.05）
    for scale in np.arange(0.8, 1.21, 0.05):
        resized_img_b = cv2.resize(img_b, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)

        h_b, w_b = resized_img_b.shape[:2]

        result = cv2.matchTemplate(img_a, resized_img_b, cv2.TM_CCOEFF_NORMED)
        threshold = 0.8
        locations = np.where(result >= threshold)
        locations = list(zip(*locations[::-1]))

        if len(locations) > 0:
            match_score = np.max(result)
            if match_score > best_match_score:
                best_match_score = match_score
                best_scale = scale
                best_locations = locations
                print(scale)

    if best_scale != 1:
        img_b = cv2.resize(img_b, None, fx=best_scale, fy=best_scale, interpolation=cv2.INTER_LINEAR)

    h_b, w_b = img_b.shape[:2]

    print(len(best_locations))
    # 在图片A上绘制红色矩形框标记匹配到的位置
    for loc in best_locations:
        top_left = loc
        bottom_right = (loc[0] + w_b, loc[1] + h_b)
        cv2.rectangle(img_a, top_left, bottom_right, (0, 0, 255), 2)

    return img_a

# # 示例用法，替换为你实际的图片路径
# image_a_path = "a.bmp"
# image_b_path = "b2.bmp"
# new_image = match_and_draw_box_with_scale(image_a_path, image_b_path)
# # 将新生成的图片保存下来，这里保存为output.jpg，可根据需求修改文件名
# cv2.imwrite("output2.jpg", new_image)

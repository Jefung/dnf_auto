import os

import cv2
import numpy as np

from auto_easy.utils import timeit_decorator


@timeit_decorator
def detect_and_draw_circles(image_path, output_file='tmp.jpg'):
    """
    在给定图片中检测圆形并使用红线框画出检测到的圆形。

    参数:
    image_path (str): 待处理图片的文件路径。

    返回:
    None
    """
    # 读取图片
    image = cv2.imread(image_path)
    if image is None:
        print(f"无法读取图片 {image_path}，请检查路径是否正确。")
        return

    # 转换为灰度图像
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    for p in [60, 50, 40, 30, 20, 10]:
        # 使用霍夫圆变换来检测圆形
        circles = cv2.HoughCircles(gray, cv2.HOUGH_GRADIENT, 1, 20,
                                   param1=p, param2=p, minRadius=20, maxRadius=26)
        if circles is None:
            circles = []
        if len(circles) == 1:
            break
        print('跳过，p({}), circle len: {}'.format(p, len(circles)))

    # 确保检测到了圆
    if circles is not None:
        circles = np.uint16(np.round(circles))

        for circle in circles[0, :]:
            # 提取圆心坐标和半径
            center = (circle[0], circle[1])
            radius = circle[2]
            # 计算内切正方形的顶点坐标
            x, y = center
            # 左上角顶点坐标
            top_left = (int(x - radius / np.sqrt(2)), int(y - radius / np.sqrt(2)))
            # 右上角顶点坐标
            top_right = (int(x + radius / np.sqrt(2)), int(y - radius / np.sqrt(2)))
            # 右下角顶点坐标
            bottom_right = (int(x + radius / np.sqrt(2)), int(y + radius / np.sqrt(2)))
            # 左下角顶点坐标
            bottom_left = (int(x - radius / np.sqrt(2)), int(y + radius / np.sqrt(2)))

            # 获取内切正方形区域的坐标（确保坐标值在图像范围内）
            x_min = max(0, min(top_left[0], top_right[0], bottom_right[0], bottom_left[0]))
            y_min = max(0, min(top_left[1], top_right[1], bottom_right[1], bottom_left[1]))
            x_max = min(image.shape[1], max(top_left[0], top_right[0], bottom_right[0], bottom_left[0]))
            y_max = min(image.shape[0], max(top_left[1], top_right[1], bottom_right[1], bottom_left[1]))

            # 截取内切正方形区域
            inscribed_square = image[y_min:y_max, x_min:x_max]
            output_file_name = os.path.join(output_file)
            cv2.imwrite(output_file_name, inscribed_square)

            # 用红色（BGR格式中为(0, 0, 255)）绘制圆形的边框
            # cv2.circle(image, center, radius, (0, 0, 255), 2)

            # 用红色（BGR格式中为(0, 0, 255)）绘制内切正方形的四条边
            cv2.line(image, top_left, top_right, (0, 0, 255), 2)  # 上边
            cv2.line(image, top_right, bottom_right, (0, 0, 255), 2)  # 右边
            cv2.line(image, bottom_right, bottom_left, (0, 0, 255), 2)  # 下边
            cv2.line(image, bottom_left, top_left, (0, 0, 255), 2)  # 左边    # 展示绘制后的图片

    # cv2.imshow('Detected Circles', image)
    # cv2.waitKey(0)
    # cv2.destroyAllWindows()
    return image

# 示例图片路径，你需要替换为实际的图片路径
# image_path = "a4.bmp"
# detect_and_draw_circles(image_path)

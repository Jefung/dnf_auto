# 示例图片路径，你需要替换为实际的图片路径

from tools.skill_match.pic_a_match_b import *
from tools.skill_match.pic_match_circle import *

image_path = "b.bmp"
image1 = detect_and_draw_circles(image_path, "tmp1.jpg")

image2 = match_and_draw_box_with_scale("a.bmp", "tmp1.jpg")
cv2.imwrite("tmp2.jpg", image2)
# 将新生成的图片保存下来，这里保存为output.jpg，可根据需求修改文件名

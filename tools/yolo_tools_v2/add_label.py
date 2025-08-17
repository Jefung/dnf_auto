import os

from auto_easy.utils.file_util import get_files


def add_label(project):
    dataset_dir = r"D:\yolo\datasets"
    src_dir = os.path.join(dataset_dir, project)
    src_img_dir = os.path.join(src_dir, "images")
    src_label_dir = os.path.join(src_dir, "labels")
    src_files = get_files(src_img_dir, file_ext=".jpg")

    print(src_files)
    for file in src_files:
        # 获取基本名称（带扩展名）
        base_name_with_ext = os.path.basename(file)

        # 去掉扩展名，仅保留文件名
        base_name = os.path.splitext(base_name_with_ext)[0]
        target_file = os.path.join(src_label_dir, base_name + '.txt')
        print(target_file)
        with open(target_file, 'w') as f:
            f.write('0 0.133333 0.729670 0.035417 0.070330\n')


add_label('lp')

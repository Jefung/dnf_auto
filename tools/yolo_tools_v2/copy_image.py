import os
import random
import shutil

from auto_easy.utils.file_util import get_files


def copy_image(src_project, dst_project):
    dataset_dir = r"D:\yolo\datasets"
    src_dir = os.path.join(dataset_dir, src_project)
    src_img_dir = os.path.join(src_dir, "images")

    dst_dir = os.path.join(dataset_dir, dst_project)
    dst_img_dir = os.path.join(dst_dir, "images")

    src_files = get_files(src_img_dir, file_ext=".jpg")
    random_selection = random.sample(src_files, 30)
    for i, file in enumerate(random_selection):
        target_file = os.path.join(dst_img_dir, f'{src_project}_{i}.jpg')
        print(f'copy {file} to {target_file}')
        shutil.copyfile(file, target_file)

    # print(random_selection)


copy_image(src_project='dhxbx_v2', dst_project='lp')
copy_image(src_project='nshy', dst_project='lp')
copy_image(src_project='fsdsyc1', dst_project='lp')

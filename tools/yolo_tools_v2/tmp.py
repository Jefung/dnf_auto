import os

from auto_easy.utils.file_util import get_files

files = get_files(r'E:\repo\dnf_tool\biz\det_pic\pics\技能\剑宗')


# print(files)

def rename(file_path):
    # pass
    new_path = file_path.replace("&&&", "$$$")
    os.rename(file_path, new_path)


for f in files:
    rename(f)

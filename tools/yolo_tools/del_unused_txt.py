import os


def sync_files(dir_a, dir_b):
    """
    找出目录夹A下的所有文件，然后从目录夹B中删除和A下文件名称不一致的文件。
    文件名称一致判断标准是剔除后缀扩展名后一样。

    :param dir_a: 目录夹A的路径
    :param dir_b: 目录夹B的路径
    """
    # 用于存储目录夹A中文件的名称（剔除后缀）
    file_names_a = set()
    # 遍历目录夹A，获取所有文件名称（剔除后缀）
    for root, dirs, files in os.walk(dir_a):
        for file in files:
            file_name_without_extension = os.path.splitext(file)[0]
            file_names_a.add(file_name_without_extension)

    # 遍历目录夹B，删除名称不一致的文件
    for root, dirs, files in os.walk(dir_b):
        for file in files:
            file_name_without_extension = os.path.splitext(file)[0]
            if file_name_without_extension not in file_names_a:
                file_path = os.path.join(root, file)
                os.remove(file_path)
                print('删除: {}'.format(file_path))


sync_files(
    r'D:\yolo\datasets\dhxbx_v2\images',
    r'D:\yolo\datasets\dhxbx_v2\labels'
)

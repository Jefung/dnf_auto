import os
import re


def rename_files(dir_path, prefix_a, prefix_b):
    """
    根据指定规则对目录下的文件进行重命名。

    参数:
    dir_path (str): 要操作的目录路径
    prefix_a (str): 需要重命名的文件所匹配的前缀
    prefix_b (str): 用于编号递增及提取最大编号的文件名前缀

    返回:
    list: 元素为元组的列表，每个元组包含旧文件名和新文件名
    """
    result = []
    # 用于记录prefix_b前缀对应的最大编号，初始化为0
    max_number = 0
    # 第一步，查找匹配prefix_b的文件，确定最大编号
    pattern_b = re.compile(rf"^{prefix_b}(\d+)\.(\w+)$")
    for root, _, files in os.walk(dir_path):
        for file in files:
            file_path = os.path.join(root, file)
            match_b = pattern_b.match(file)
            if match_b:
                current_number = int(match_b.group(1))
                max_number = max(max_number, current_number)

    # 第二步，查找匹配prefix_a的文件并进行重命名
    pattern_a = re.compile(rf"^{prefix_a}.*")
    current_number = max_number
    for root, _, files in os.walk(dir_path):
        for file in files:
            file_path = os.path.join(root, file)
            if pattern_a.match(file):
                old_name = file
                match_b = pattern_a.match(file)
                # 获取文件扩展名
                file_extension = os.path.splitext(file)[-1]
                current_number += 1
                current_number_str = "%04d" % current_number
                new_name = f"{prefix_b}{current_number_str}{file_extension}"
                new_file_path = os.path.join(root, new_name)
                # os.rename(file_path, new_file_path)
                result.append((old_name, new_name))
    return result


if __name__ == '__main__':
    folder = r'D:\yolo\datasets\adgd'
    images_dir = os.path.join(folder, 'images')
    labels_dir = os.path.join(folder, 'labels')
    target_files = rename_files(images_dir, '2025', '怪物_adgd_')

    for v in target_files:
        old = v[0]
        new = v[1]
        # print(old,new)
        # continue
        if os.path.exists(os.path.join(images_dir, old)):
            print("重命名: {}->{}".format(os.path.join(images_dir, old), os.path.join(images_dir, new)))
            os.rename(os.path.join(images_dir, old), os.path.join(images_dir, new))

        old2 = os.path.splitext(old)[0] + '.txt'
        new2 = os.path.splitext(new)[0] + '.txt'
        if os.path.exists(os.path.join(labels_dir, old2)):
            print("重命名: {}->{}".format(os.path.join(labels_dir, old2), os.path.join(labels_dir, new2)))
            os.rename(os.path.join(labels_dir, old2), os.path.join(labels_dir, new2))
            # print("重命名: {}->{}".format(old2,new2))
            # print(old2)
            # print(new2)
            # os.rename(old2, new2)

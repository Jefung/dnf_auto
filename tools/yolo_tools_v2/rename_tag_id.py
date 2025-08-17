import os

from auto_easy.utils.file_util import get_files


def proc_tag_line(file, words) -> list:
    pass


def proc_label(dir, proc_line_func):
    dir = os.path.join(dir, 'labels')
    files = get_files(dir, file_ext=".txt")
    for file_path in files:
        with open(file_path, 'r', encoding='utf - 8') as file:
            old_lines = file.readlines()
            old_lines = [line.strip() for line in old_lines]

        new_lines = []
        changed_lines = []
        for old_line in old_lines:
            new_line = proc_line_func(old_line)

            if new_line:
                new_lines.append(new_line)

            if new_line != old_line:
                changed_lines.append(f'行变更: {old_line} -> {new_line}')

        if old_lines == new_lines:
            continue
        # print(old_lines, new_lines)
        # 写回文件
        print('############## 开始处理变更的文件: {}'.format(file_path))
        for line in changed_lines:
            print(line)

        with open(file_path, 'w', encoding='utf - 8') as file:
            new_content = '\n'.join(new_lines)
            file.write(new_content)
        print('重写文件: {}'.format(file_path))


import sys
import io


# 创建一个类来捕获 print 输出
class ListPrinter(io.StringIO):
    def __init__(self):
        super().__init__()
        self.lines = []

    def write(self, message):
        # 每次写入都保存到列表中
        self.lines.append(message)


# 捕获输出到列表
def capture_print_output(func):
    # 创建 ListPrinter 实例
    list_printer = ListPrinter()
    # 保存原始 sys.stdout
    original_stdout = sys.stdout
    # 重定向 sys.stdout 到 list_printer
    sys.stdout = list_printer
    try:
        # 调用目标函数
        func()
    finally:
        # 恢复原始 stdout
        sys.stdout = original_stdout
    return list_printer.lines


def del_label_line(project_name, tag_id):
    dataset_dir = r"D:\yolo\datasets"
    target_directory = os.path.join(dataset_dir, project_name)
    tag_id = int(tag_id)

    def _proc_line(line):
        ls = line.split(' ')
        if len(ls) > 0 and int(ls[0]) != tag_id:
            return line
        return None

    def _f():
        print('调用函数')
        proc_label(target_directory, _proc_line)

    output = capture_print_output(_f)
    print(type(output))
    print(output)
    return ''.join(output)


if __name__ == '__main__':
    # 目标目录
    # dataset_dir = r"D:\yolo\datasets"
    project_name = 'nshy'
    # target_directory = os.path.join(dataset_dir, project_name)

    # 删除标签
    del_label_line(project_name, tag_id=100)

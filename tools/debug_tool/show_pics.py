import os
import sys

from biz.win_core import biz_auto, init_auto_core


def get_variable_values(file_path):
    # 获取文件的绝对路径
    abs_file_path = os.path.abspath(file_path)

    # 获取文件所在的目录
    dir_path = os.path.dirname(abs_file_path)

    # 将文件所在目录添加到 Python 的模块搜索路径中
    sys.path.insert(0, dir_path)

    # 获取文件名（不包含扩展名）
    module_name = os.path.splitext(os.path.basename(file_path))[0]

    try:
        # 动态导入模块
        module = __import__(module_name)

        # 获取所有全局变量
        variables = {name: value for name, value in module.__dict__.items()
                     if not name.startswith('__') and not callable(value)}

        return variables

    except Exception as e:
        print(f"Error occurred while importing the module: {e}")
        return {}

    finally:
        # 清理：从sys.path中移除添加的路径
        sys.path.pop(0)


# 使用示例
file_path = r'E:\repo\dnf_tool\biz\det_pic\pic_name.py'
variables = get_variable_values(file_path)
pic_names = []
# print("变量及其值:")
for name, value in variables.items():
    pic_names.append(value)
    # print(f"{name}: {value}")

init_auto_core(1)
# set_env('window_prefix', 'Phone-VB')
biz_auto().debug_find_pics_and_show(pic_names)

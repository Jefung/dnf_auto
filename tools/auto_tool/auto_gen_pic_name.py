import os

from pypinyin import lazy_pinyin

from auto_easy import loop_with_sleep
from biz.win_core import biz_auto


def array_to_camelcase(arr, first=False):
    result = ""
    for s in arr:
        for index, element in enumerate(s):
            if element.isdigit():
                result += element
                continue
            if first:
                if index == 0:
                    result += element.capitalize()
            else:
                if index == 0:
                    result += element.capitalize()
                else:
                    result += element.lower()
    return result


def cvt_chinese(s):
    py_list = lazy_pinyin(s)
    return array_to_camelcase(py_list)


def cvt_chinese2(s):
    py_list = lazy_pinyin(s)
    return array_to_camelcase(py_list, True)


pre_lines = []


def convert_and_write_files(target_file, exclude_prefix=[]):
    """
    将指定目录下子目录中的文件按要求格式转换并写入目标文件

    参数:
    source_dir (str): 要读取的源目录路径
    target_file (str): 要写入的目标文件（.py文件）路径
    """
    biz_auto().load_all_pic()
    global pre_lines
    if len(pre_lines) == 0 and os.path.exists(target_file):
        with open(target_file, 'r', encoding='utf-8') as f:
            pre_lines = f.readlines()
    lines = []
    for pic in biz_auto().pic_list:
        name = pic.name
        ignore = False
        for prefix in exclude_prefix:
            if name.startswith(prefix):
                ignore = True
                break
        if ignore:
            continue

        var_name = name.replace('/', '_')
        var_name = cvt_chinese2(var_name)
        var_val = name
        formatted_line = "{} = '{}'\n".format(var_name, var_val)
        if formatted_line in lines:
            continue
        lines.append(formatted_line)
    if lines == pre_lines:
        return
    with open(target_file, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    for line in lines:
        if line not in pre_lines:
            print('新增行: {}'.format(line))
    pre_lines = lines


def gen_pic_names_one():
    target = r'E:\repo\dnf_tool\biz\det_pic\pic_name.py'
    convert_and_write_files(target, exclude_prefix=['职业技能'])


if __name__ == "__main__":
    # print(cvt_chinese2('技能/10'))
    # gen_pic_names_one()
    loop_with_sleep(9999, 3, gen_pic_names_one)
    pass
    # for i in range(999999999):
    #     convert_and_write_files(r'/biz/det_pic/pics', target)
    #     print('重写',target)
    #     time.sleep(5)

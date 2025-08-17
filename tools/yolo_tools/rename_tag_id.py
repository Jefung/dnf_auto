import os


def rename_line_prefix(target_directory, old_prefix, new_prefix, file_prefix=''):
    old_prefix = str(old_prefix)
    new_prefix = str(new_prefix)
    print(old_prefix, new_prefix, file_prefix)
    # 遍历目录下的文件
    for root, dirs, files in os.walk(target_directory):
        for file in files:
            # print(file)
            if file.startswith(file_prefix):
                file_path = os.path.join(root, file)
                with open(file_path, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                flag = False
                new_lines = []
                for line in lines:

                    prefix = ''
                    if line.startswith(old_prefix):
                        prefix = old_prefix

                    if prefix != '':
                        print(f'{prefix} -> {new_prefix}')
                        new_line = line.replace(old_prefix, new_prefix, 1)
                        new_lines.append(new_line)
                        flag = True
                    else:
                        new_lines.append(line)
                if flag:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.writelines(new_lines)
                    print('rewrite {}'.format(file_path))


if __name__ == '__main__':
    # 目标目录
    target_directory = r"D:\yolo\datasets\dhxbx_v2\labels"
    # 要匹配的文件名前缀
    file_prefix = ""
    # 修改后的前缀
    old_prefixs = ['21 ']
    # 10: 怪物-蓝色海怪
    # 11: 怪物-紫色海怪
    # 12: 怪物-绿色鳄鱼
    # 13: 怪物-橙色女人鱼
    # 16: 怪物-黄壳乌龟
    # 17: 怪物-绿壳乌龟
    # 18: 怪物-白壳乌龟
    # 19: 怪物-蓝色女人鱼
    # 20: 怪物-背炮乌龟
    # 22: 怪物-绿色海怪
    # 23: 怪物-紫色女人鱼
    # 26: 怪物-dhxbx
    # 27: 怪物-dhxbx-领主
    # 21: 怪物-领主烈焰海波迪尔
    new_prefix = "27 "
    for old in old_prefixs:
        rename_line_prefix(target_directory, old, new_prefix, file_prefix=file_prefix)

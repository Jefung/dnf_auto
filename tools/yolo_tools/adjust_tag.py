import yaml

from tools.yolo_tools.rename_tag_id import rename_line_prefix


# 读取YAML文件
def read_yaml_file(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        data = yaml.safe_load(file)
    return data


# 修改names字段内容
def modify_names(data, new_names):
    if 'names' in data:
        data['names'] = new_names
    return data


# 将修改后的数据写回YAML文件
def write_yaml_file(file_path, data):
    with open(file_path, 'w', encoding='utf-8') as file:
        yaml.dump(data, file, default_flow_style=False, allow_unicode=True)


# 计算
old_tags = """
  0: 人物-黑钻
  1: 人物-叶子
  2: 路标-三角
  3: 路标-移动
  4: 建筑-小桥
  5: 人物-段位-1段
  6: 人物-工会图标
  7: 路标-大三角
  8: 建筑-入口-门柱
  9: 人物-称号-超新星
  10: 怪物-蓝色海怪
  11: 怪物-紫色海怪
  12: 怪物-绿色鳄鱼
  13: 怪物-橙色女人鱼
  14: 物品-蓝色物品
  15: 物品-白色物品
  16: 怪物-黄壳乌龟
  17: 怪物-绿壳乌龟
  18: 怪物-白壳乌龟
  19: 怪物-蓝色女人鱼
  20: 怪物-背炮乌龟
  21: 怪物-领主烈焰海波迪尔
  22: 怪物-绿色海怪
  23: 怪物-紫色女人鱼
  24: 路标-领主
  25: 物品-紫色物品
  26: 怪物-dhxbx
  27: 怪物-dhxbx-领主
  28: 物品-橙色
  29: 怪物-fydsyc
"""

new_tags = """
  0: 人物-黑钻
  1: 人物-叶子
  5: 人物-段位-1段
  6: 人物-工会图标
  9: 人物-称号-超新星
  15: 物品-白色物品
  14: 物品-蓝色物品
  25: 物品-紫色物品
  28: 物品-橙色
  24: 路标-领主
  2: 路标-三角
  3: 路标-移动
  7: 路标-大三角
  29: 怪物-fydsyc
  27: 怪物-dhxbx-领主
  26: 怪物-dhxbx
  8: 建筑-入口-门柱
  4: 建筑-小桥
"""


def str_to_dict(str, reorder=False):
    result_dict = {}
    lines = str.strip().splitlines()
    idx = 0
    for line in lines:
        line = line.strip()
        if line:
            parts = line.split(':')
            key = int(parts[0].strip())
            if reorder:
                key = idx
            idx = idx + 1
            value = parts[1].strip()
            result_dict[int(key)] = value
    return result_dict


old_dict = str_to_dict(old_tags)
new_dict = str_to_dict(new_tags, reorder=True)


def get_extra_kv(m1, m2):
    extra_kv = {}
    for key, val in m1.items():
        if val not in m2.values():
            extra_kv[key] = val
    return extra_kv


del_dict = get_extra_kv(old_dict, new_dict)
print('待删除的tag: ', del_dict)


def compare_maps(m1, m2):
    value_to_keys_m1 = {}
    value_to_keys_m2 = {}
    # 第一步：构建值到键的映射字典，分别针对m1和m2
    for key in m1:
        value = m1[key]
        if value in value_to_keys_m1:
            value_to_keys_m1[value].append(key)
        else:
            value_to_keys_m1[value] = [key]

    for key in m2:
        value = m2[key]
        if value in value_to_keys_m2:
            value_to_keys_m2[value].append(key)
        else:
            value_to_keys_m2[value] = [key]

    # 第二步：找出在两个字典中值相同的情况，并记录键的变化
    same_value_different_keys = {}
    for value in set(value_to_keys_m1.keys()) & set(value_to_keys_m2.keys()):
        keys_m1 = value_to_keys_m1[value]
        keys_m2 = value_to_keys_m2[value]
        for key_m1 in keys_m1:
            for key_m2 in keys_m2:
                if key_m1 != key_m2:
                    if value not in same_value_different_keys:
                        same_value_different_keys[value] = []
                    same_value_different_keys[value].append((key_m1, key_m2))
    return same_value_different_keys


result = compare_maps(old_dict, new_dict)
print('待变更的标签id: ', result)

target_dir = r'D:\yolo\datasets\dhxbx_v2\labels'
for k, v in result.items():
    # print(v)
    rename_line_prefix(target_dir, str(v[0][0]) + ' ', 'tmprename' + str(v[0][1]) + ' ')
for k, v in result.items():
    rename_line_prefix(target_dir, 'tmprename' + str(v[0][1]) + ' ', str(v[0][1]) + ' ')

# 示例用法
file_path = r'D:\yolo\datasets\dhxbx_v2\dhxbx_v2.yaml'  # 替换为实际的YAML文件路径
original_data = read_yaml_file(file_path)

# 构造新的names内容示例，这里你可以按照自己的需求修改具体的值
new_names = new_dict
print(new_names)

modified_data = modify_names(original_data, new_names)
write_yaml_file(file_path, modified_data)

# 目标目录
import os

id_2_name = {
    "0": "人物-黑钻",
    "1": "人物-叶子",
    "2": "路标-三角",
    "3": "路标-移动",
    "4": "建筑-小桥",
    "5": "人物-段位-1段",
    "6": "人物-工会图标",
    "7": "路标-大三角",
    "8": "建筑-入口-门柱",
    "9": "人物-称号-超新星",
    "10": "怪物-蓝色海怪",
    "11": "怪物-紫色海怪",
    "12": "怪物-绿色鳄鱼",
    "13": "怪物-橙色女人鱼",
    "14": "物品-蓝色物品",
    "15": "物品-白色物品",
    "16": "怪物-黄壳乌龟",
    "17": "怪物-绿壳乌龟",
    "18": "怪物-白壳乌龟",
    "19": "怪物-蓝色女人鱼",
    "20": "怪物-背炮乌龟",
    "21": "怪物-领主烈焰海波迪尔",
    "22": "怪物-绿色海怪",
    "23": "怪物-紫色女人鱼",
    "24": "路标-领主",
    "25": "物品-紫色物品",
    "26": "怪物-fydsyc",
    "27": "物品-橙色",
    "28": "怪物-dhxbx-领主",
    "29": "怪物-dhxbx"
}
target_directory = r"D:\yolo\datasets\adgd\labels"
d = {}
d2 = {}
tag_reindex = {}

# 遍历目录下的文件
for root, dirs, files in os.walk(target_directory):
    for file in files:
        # print(file)
        file_path = os.path.join(root, file)
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        new_lines = []
        for line in lines:
            if len(line) == 0:
                continue
            tag_id = line.split(' ')[0]
            if tag_id == '25':
                print(file)
            name = '{}({})'.format(tag_id, id_2_name.get(tag_id, 'dft'))
            d[name] = d.get(name, 0) + 1
            # d2[id_2_name[tag_id]] = d[tag_id]
            if tag_reindex.get(name) is None:
                tag_reindex[name] = file_path

for k, v in d.items():
    print(k, v, tag_reindex.get(k))
# print(d2)
# print(tag_reindex)

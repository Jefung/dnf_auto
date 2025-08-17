def count_diff_chars(str1, str2):
    # 确保两个字符串长度相同
    if len(str1) != len(str2):
        raise ValueError("Both strings must have the same length")
        # 计算不同字符的个数
    count = 0
    for ch1, ch2 in zip(str1, str2):
        if ch1 != ch2:
            count += 1
    return count


# print(count_diff_chars('暗狱庵刹','暗狱魔刹'))

class SkillInfo:
    def __init__(self):
        self.name = ''
        self.level = ''
        self.pic_path = ''
        self.box = None  # 截取技能时的位置, debug使用
        self.type = ''
        self.study_times = ''
        self.match_box = None  # 匹配的位置
        self.match_scale = 1  # 匹配时缩放比例
        self.name_img = None

    def __str__(self):
        return f'{self.level}-{self.name}:{self.box};{self.pic_path}'

    def is_same(self, other):
        if self.level != other.level:
            return False
        if self.type != other.type:
            return False
        if self.study_times != other.study_times:
            return False
        if len(self.name) != len(other.name):
            return False
        diff_count = count_diff_chars(self.name, other.name)
        return diff_count <= len(self.name) / 2

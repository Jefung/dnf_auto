from biz.models import YoloItem, ItemT, Point


class YoloItemRole(YoloItem):
    @property
    def itype(self):
        return ItemT.Role

    @staticmethod
    def can_new_obj(input: str) -> bool:
        return '人物' in input


# 人物名称左边的黑钻
class AIItemRoleHeiZuan(YoloItemRole):
    @property
    def middle_point(self) -> Point:
        box_mid = self.box.get_mid_point()
        return box_mid.gen_point(-32, 144)

    @staticmethod
    def can_new_obj(input: str) -> bool:
        return '人物-黑钻' in input or '角色' in input


# 工会图标or段位
class AIItemRoleNameLeftIcon(YoloItemRole):
    @property
    def middle_point(self) -> Point:
        box_mid = self.box.get_mid_point()
        return box_mid.gen_point(54, 162)

    @staticmethod
    def can_new_obj(input: str) -> bool:
        return '人物-段位' in input or '人物-工会图标' in input


# 人物名称右边的叶子
class AIItemRoleLeaf(YoloItemRole):
    @property
    def middle_point(self) -> Point:
        box_mid = self.box.get_inner_point(0.5, 0.5)
        return box_mid.gen_point(-45, 159)

    @staticmethod
    def can_new_obj(input: str) -> bool:
        return '人物-叶子' in input


# 人物的称号
class AIItemRoleTitle(YoloItemRole):
    @property
    def middle_point(self) -> Point:
        box_mid = self.box.get_inner_point(0.5, 0.5)
        return box_mid.gen_point(8, 179)

    @staticmethod
    def can_new_obj(input: str) -> bool:
        return '人物-称号' in input


if __name__ == '__main__':
    s = "人物-黑钻-xxx"
    print(YoloItem.can_new_obj(s))
    print(YoloItemRole.can_new_obj(s))
    print(AIItemRoleHeiZuan.can_new_obj(s))
    item = AIItemRoleHeiZuan('test_pics', 0.9, 1, 1, 1, 1)
    item.can_new_obj(s)

from auto_easy.models import YoloItem, ItemT, Point


class YoloItemMonster(YoloItem):
    @property
    def itype(self):
        return ItemT.Monster

    @property
    def middle_point(self) -> Point:
        bottom_mid_point = self.box.get_inner_point(0.5, 1)
        new_point = bottom_mid_point.gen_point(10, 0)
        return new_point

    @staticmethod
    def can_new_obj(input: str) -> bool:
        return '怪物' in input


class AIItemBoss(YoloItemMonster):
    @staticmethod
    def can_new_obj(input: str) -> bool:
        return '怪物' in input and '领主' in input

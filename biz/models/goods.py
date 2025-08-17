from biz.models import YoloItem, ItemT, Point


class YoloItemGoods(YoloItem):
    @property
    def itype(self):
        return ItemT.Goods

    @property
    def middle_point(self) -> Point:
        mid_point = self.box.get_mid_point()
        return mid_point.gen_point(0, 50)

    @staticmethod
    def can_new_obj(input: str) -> bool:
        return '物品' in input


class AIItemGoodsCS(YoloItemGoods):
    @staticmethod
    def can_new_obj(input: str) -> bool:
        return '物品' in input and '橙色' in input

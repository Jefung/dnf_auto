from auto_easy.models import YoloItem, ItemT, Point


class YoloItemGuidePost(YoloItem):
    @property
    def itype(self):
        return ItemT.GuidePost

    @staticmethod
    def can_new_obj(input: str) -> bool:
        return '路标' in input


class AIItemGuidePostSanjiao(YoloItemGuidePost):

    @staticmethod
    def can_new_obj(input: str) -> bool:
        return '路标-三角' in input


class AIItemGuideFinal(YoloItemGuidePost):
    @property
    def middle_point(self) -> Point:
        mid_point = self.box.get_mid_point()
        # print(mid_point, self.src_box)
        # 先判断左右
        if (self.src_box.height * (1 / 4) < mid_point.y < self.src_box.height * (
                3 / 4)) and mid_point.x < self.src_box.width * (1 / 4):
            return mid_point.gen_point(-40, 0)
        if (self.src_box.height * (1 / 4) < mid_point.y < self.src_box.height * (
                3 / 4)) and mid_point.x > self.src_box.width * (3 / 4):
            return mid_point.gen_point(40, 0)
        # 判断上下
        if (self.src_box.width * (1 / 4) < mid_point.x < self.src_box.width * (
                3 / 4)) and mid_point.y < self.src_box.height * (1 / 4):
            return mid_point.gen_point(0, -100, max_x=self.src_box.width, max_y=self.src_box.height)
        if (self.src_box.width * (1 / 4) < mid_point.x < self.src_box.width * (
                3 / 4)) and mid_point.y > self.src_box.height * (3 / 4):
            return mid_point.gen_point(0, 100, max_x=self.src_box.width, max_y=self.src_box.height)

        return mid_point


class AIItemGuidePostYD(AIItemGuideFinal):
    @staticmethod
    def can_new_obj(input: str) -> bool:
        return '路标-移动' in input


class AIItemGuidePostDSJ(AIItemGuideFinal):
    @staticmethod
    def can_new_obj(input: str) -> bool:
        return '路标-大三角' in input


class AIItemGuidePostLZ(AIItemGuideFinal):
    @staticmethod
    def can_new_obj(input: str) -> bool:
        return '路标-领主' in input


class AIItemGuidePostCircle(YoloItemGuidePost):

    @staticmethod
    def can_new_obj(input: str) -> bool:
        return '路标-圆圈' in input

    @property
    def middle_point(self) -> Point:
        return self.box.get_mid_point()


class AIItemGuideSpecial(AIItemGuideFinal):
    @staticmethod
    def can_new_obj(input: str) -> bool:
        return '路标-特殊' in input
    #
    # @property
    # def middle_point(self) -> Point:
    #     mid_point = self.box.get_mid_point()
    #     # print(mid_point, self.src_box)
    #     # 先判断左右
    #     if mid_point.x < self.src_box.width * (1 / 4):
    #         return mid_point.gen_point(-40, 0)
    #     if mid_point.x > self.src_box.width * (3 / 4):
    #         return mid_point.gen_point(40, 0)
    #     # 判断上下
    #     if mid_point.y < self.src_box.height * (1 / 4):
    #         return mid_point.gen_point(0, -40, max_x=self.src_box.width, max_y=self.src_box.height)
    #     if mid_point.y > self.src_box.height * (3 / 4):
    #         return mid_point.gen_point(0, 80, max_x=self.src_box.width, max_y=self.src_box.height)
    #     return mid_point


class YoloItemBuildingMZ(YoloItem):
    @staticmethod
    def can_new_obj(input: str) -> bool:
        return '建筑' in input and '门柱' in input


class YoloItemHintRemoteMonster(YoloItem):
    @staticmethod
    def can_new_obj(input: str) -> bool:
        return '提示-远程怪物三角' in input

    def in_right(self):
        if self.middle_point.x > self.src_box.width * (3 / 4):
            return True
        return False


class YoloItemHintOpenDoor(YoloItem):
    @staticmethod
    def can_new_obj(input: str) -> bool:
        return '提示-机关' in input


class YoloItemHintGroundTrap(YoloItem):
    @staticmethod
    def can_new_obj(input: str) -> bool:
        return '提示-地面陷阱' in input

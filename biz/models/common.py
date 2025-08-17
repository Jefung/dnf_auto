from auto_easy import YoloItem


class YoloItemWheel(YoloItem):
    @staticmethod
    def can_new_obj(input: str) -> bool:
        return '轮盘' in input

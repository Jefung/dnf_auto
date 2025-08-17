from auto_easy.models import MYoloItem, YoloItem, ItemT
from biz.constant import ExecNoAIItem


def get_good_item(ai_result: MYoloItem) -> list[YoloItem]:
    # todo: 后续支持多个维度识别人物（黑钻、称号、段位等）
    item = ai_result.get_items_by_type(ItemT.Goods)
    if item is None:
        raise ExecNoAIItem
    return item

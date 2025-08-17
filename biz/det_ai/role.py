import time

from auto_easy import MYoloItem
from auto_easy.utils.time_util import Timeout
from biz.det_ai.detect import get_ai_result
from biz.models import YoloItem, ItemT, AIItemRoleHeiZuan, AIItemRoleTitle, AIItemRoleLeaf, \
    AIItemRoleNameLeftIcon


def get_role(ai_result: MYoloItem) -> YoloItem:
    return ai_result.get_item_by_type(
        ItemT.Role,
        cls_order_list=[AIItemRoleNameLeftIcon, AIItemRoleTitle, AIItemRoleLeaf, AIItemRoleHeiZuan],
    )


def det_role() -> YoloItem:
    mdet = get_ai_result()
    return get_role(mdet)


def loop_get_role(to_ms=1000) -> YoloItem:
    to = Timeout(to_ms / 1000)
    while to.not_timeout():
        det = get_ai_result()
        role = get_role(det)
        if role is not None:
            return role
        time.sleep(0.1)
    return None


def loop_exists_role(to_ms=1000) -> bool:
    return loop_get_role(to_ms=to_ms) is not None


if __name__ == '__main__':
    pass

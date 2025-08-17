import time

from auto_easy.utils import Timeout
from auto_easy.utils import logger
from biz.win_core import biz_auto


def pic_det_and_click(pic_name, to_ms=1000, before_sleep_ms=0, after_sleep_ms=0) -> bool:
    det = biz_auto().loop_find_pics(pic_name, to=to_ms / 1000)
    if not det.check(includes=[pic_name]):
        logger.error("[识别] 图片点击失败，无法识别. {}".format(pic_name))
        return False
    logger.info("[点击] 点击图片({}), ".format(pic_name))
    biz_auto().left_click_in_box(det.box, bf_sleep=before_sleep_ms / 1000, af_sleep=after_sleep_ms / 1000)
    return True


def order_click_pic(pic_list, one_to_ms=3000, one_sleep_ms=300):
    for pic in pic_list:
        if not pic_det_and_click(pic, one_to_ms, after_sleep_ms=one_sleep_ms):
            logger.error(f'[点图] 连续点击图片失败, 目标图片列表: {pic_list}, 失败图片: {pic}')
            return False
    return True


def click_with_pics_name(pic_list, allow_exit=False):
    timeout = Timeout(len(pic_list) * 3)
    for pic in pic_list:
        # logger.debug('')
        while timeout.not_timeout():
            mdet = biz_auto().find_pics(pic)
            exists = mdet.is_detected

            # 运行中途跳出，比如 A->B->C, 执行完A后，如果B不存在，则跳出
            if allow_exit and not exists:
                return True

            if exists:
                sleep_ms = 2000 if allow_exit else 500
                biz_auto().left_click_in_box(mdet.box, af_sleep=sleep_ms / 1000)
                break
            time.sleep(0.2)

    if timeout.is_timeout():
        logger.error("按图片顺序点击超时，图片顺序：{}".format(pic_list))
        return False
    return True

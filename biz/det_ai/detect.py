import time

from auto_easy import Timeout, cache_with_custom_time
from auto_easy.models import MYoloItem
from biz.models import AIItemGuidePostYD, AIItemGuidePostSanjiao
from biz.win_core import biz_auto, init_auto_core


# @timeit_decorator
@cache_with_custom_time(0.01)
def get_ai_result() -> MYoloItem:
    return biz_auto().yolo_predict()


def loop_get_ai_result(include, to_sec=1, sleep_sec=0.1) -> (MYoloItem):
    to = Timeout(to_sec)
    while to.not_timeout():
        det = get_ai_result()
        if det.check(include):
            return det
        time.sleep(sleep_sec)
    return det


# 尽可能返回包含指定IType的识别结果
# @timeit_decorator
def get_ai_result_with_itype(itype, max_lag_ms=0, retry_times=3):
    for _ in range(retry_times):
        result = get_ai_result(max_lag_ms)
        if isinstance(itype, list):
            if result.exists_types(itype):
                return result
        else:
            if result.exists_type(itype):
                return result
    return result

if __name__ == '__main__':
    init_auto_core(1)
    print(get_ai_result().check(include=[AIItemGuidePostYD]))

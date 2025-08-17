from auto_easy import PicDetConf, Box
from auto_easy.utils import logger
from auto_easy.utils import loop_with_sleep
from biz.det_pic import JS_PL0
from biz.win_core import biz_auto


def det_role_no_pl() -> bool:
    conf = PicDetConf()
    conf.box = Box(57, 28, 153, 59)
    mdet = biz_auto().loop_find_pics(JS_PL0, to=0.3, det_conf=conf)
    return mdet.is_detected


if __name__ == '__main__':
    loop_with_sleep(10, 1, det_role_no_pl, logger=logger)
    # print(det_role_no_pl())

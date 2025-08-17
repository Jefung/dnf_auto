from auto_easy import get_auto_core
from biz.det_pic import ZJM_XJAN, ZJM_SZAN
from biz.models.ctx_dnf import DNFCtx


def check_in_town(ctx: DNFCtx):
    pic_names = [ZJM_XJAN, ZJM_SZAN]
    return get_auto_core().loop_find_pics(pic_names, to=1, min_det_num=1).is_detected
    # return ExecutorPicDet(pic_names, det_to=5).run(ctx)

from auto_easy.models.ctx import DepInfo
from auto_easy.utils import logger
from biz.click import pic_det_and_click
from biz.det_pic import ST_TGFP
from biz.models.ctx_dnf import DNFCtx
from biz.scenes import ExecutorDep
from biz.win_core import biz_auto


class ExecTurnOverWard(ExecutorDep):
    def __init__(self):
        super().__init__("通关翻牌")

    @property
    def dep_info(self):
        return DepInfo(
            pic_includes=[ST_TGFP]
        )

    def _exec_optional(self, ctx: DNFCtx) -> bool:
        # TODO: 设置允许点击哪张图片
        if not pic_det_and_click(ST_TGFP, to_ms=500, before_sleep_ms=500, after_sleep_ms=1000):
            logger.error("翻牌动作执行超时")
            return False

        biz_auto().loop_find_pics_not_exists(ST_TGFP, to=2)
        return True

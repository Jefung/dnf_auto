from auto_easy.models.ctx import DepInfo
from auto_easy.utils import sleep_with_ms
from biz.det_pic import ST_TGJS
from biz.models.ctx_dnf import DNFCtx
from biz.scenes import ExecutorDep


class ExecBattleSettle(ExecutorDep):
    def __init__(self):
        super().__init__("通关结算")

    @property
    def dep_info(self):
        return DepInfo(
            pic_includes=[ST_TGJS]
        )

    def _exec_optional(self, ctx: DNFCtx) -> bool:
        # TODO: 按Executor设计优化
        sleep_with_ms(400, 0.8, 1.2)
        return True

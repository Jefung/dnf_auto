from auto_easy.models.ctx import DepInfo
from auto_easy.utils import sleep_with_ms
from biz.det_pic import ST_STZLTAN, ST_FHCZ
from biz.models.ctx_dnf import DNFCtx
from biz.scenes import ExecutorDep


class ExecBlackScreen(ExecutorDep):
    def __init__(self):
        super().__init__("黑屏暂停")

    @property
    def dep_info(self):
        return DepInfo(
            pic_excludes=[ST_STZLTAN, ST_FHCZ]
        )

    def _exec_optional(self, ctx: DNFCtx) -> bool:
        sleep_with_ms(300, 0.7, 1.1)
        return True

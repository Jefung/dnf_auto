from auto_easy.models.ctx import DepInfo
from biz.models import ItemT
from biz.models.ctx_dnf import DNFCtx
from biz.scenes import ExecutorDep


class ExecFirstRoomFinish(ExecutorDep):
    def __init__(self):
        super().__init__("第一个房间结束")

    @property
    def dep_info(self):
        return DepInfo(
            ai_includes=[ItemT.GuidePost, ItemT.Role],
            ai_excludes=[ItemT.Goods, ItemT.Monster],
        )

    def _exec_optional(self, ctx: DNFCtx) -> bool:
        # TODO: 按Executor设计优化
        # move_to_next_room()
        return True

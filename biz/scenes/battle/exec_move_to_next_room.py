from auto_easy.models.ctx import DepInfo
from biz.models import ItemT
from biz.models.ctx_dnf import DNFCtx
from biz.move.move_to_next_room import move_to_next_room
from biz.scenes import ExecutorDep


class ExecMove2NextRoom(ExecutorDep):
    def __init__(self):
        super().__init__("进入到下房")

    @property
    def dep_info(self):
        return DepInfo(
            ai_includes=[ItemT.Role, ItemT.GuidePost],
        )

    def _exec_optional(self, ctx: DNFCtx) -> bool:
        # TODO: 按Executor设计优化
        move_to_next_room(ctx)
        return True

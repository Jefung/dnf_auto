from auto_easy.dag.executor import Executor
from auto_easy.models.ctx import Ctx
from biz.models.ctx_dnf import DNFCtx
from biz.move.move_random import move_random
from biz.scenes import ExecutorDepEmpty


class ExecRandomMove(Executor):
    def __init__(self):
        super().__init__("随机移动")

    def _hit_optional(self, ctx: Ctx) -> bool:
        if len(ctx.exec_his) < 10:
            return False

        # 连续调用空执行器,超过10次
        ls = ctx.exec_his[-10:]

        # 数组元素均相同,且都为ExecutorDepEmpty
        if len(set(ls)) == 1 and isinstance(ls[-1], ExecutorDepEmpty):
            return True
        return False

    def _exec_optional(self, ctx: DNFCtx) -> bool:
        # TODO: 按Executor设计优化
        move_random()
        return True

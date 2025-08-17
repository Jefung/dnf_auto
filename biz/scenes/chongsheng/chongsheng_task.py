from auto_easy import DAG, ExecutorPicClick, ExecutorTryPicClick, ExecutorPicDet, Executor, Ctx, DAGLayerLoopSwitch, \
    ExecutorPicNotExists
from biz.det_pic import *
from biz.models.ctx_dnf import DNFCtx
from biz.move.move_random import ExecutorMoveRandom
from biz.scenes import DAGAny2Town
from biz.win_core import init_auto_core


class DAGDailyChongshengEnter(DAG):
    def __init__(self):
        super().__init__('进入重生之我在地下城', retry_mode=0)

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_HD))
        self.add_layer(ExecutorPicClick(HD_XDHD))
        self.add_layer(ExecutorPicClick(HD_CSZWZDXC))
        self.add_layer(ExecutorTryPicClick(HD_CSXHPLZWX))
        self.add_layer(ExecutorTryPicClick(TY_QR))
        self.add_layer(ExecutorTryPicClick(HD_CSXHPLZWX))
        self.add_layer(ExecutorTryPicClick(TY_QR, det_to=2))
        self.add_layer(ExecutorPicDet(HD_CSXHPLZYX))
        self.add_layer(ExecutorPicClick(HD_CSKSYX))
        self.add_layer(ExecutorPicNotExists(HD_CSWFXHPL))
        self.add_layer(ExecutorPicClick(HD_CSXZJS, det_to=5))
        self.add_layer(ExecutorPicClick(HD_CSKSYX, det_to=5))


class ExecutorChongshengBattle(Executor):
    def __init__(self):
        super().__init__("玩重生之我在地下城")

    def _hit_optional(self, ctx: Ctx) -> bool:
        return True

    def _exec_optional(self, ctx: DNFCtx) -> bool:
        switch_layer = DAGLayerLoopSwitch(loop_to=15 * 9, loop_sleep=1, ignore_branch_err=True)
        switch_layer.add_branch(ExecutorPicClick(HD_CSQR, det_to=0), is_finish=True)
        switch_layer.add_branch(ExecutorPicClick(HD_CSJXYX, det_to=0))
        switch_layer.add_branch(ExecutorPicClick(HD_CSJNXZ, det_to=0, af_sleep=1))
        switch_layer.add_branch(ExecutorMoveRandom(min_sec=1, max_sec=3))
        switch_layer.run(ctx)

        switch_layer = DAGLayerLoopSwitch(loop_to=150, loop_sleep=1, ignore_branch_err=True)
        switch_layer.add_branch(ExecutorPicClick(HD_CSQR, det_to=0), is_finish=True)
        switch_layer.add_branch(ExecutorPicClick(HD_CSJXYX, det_to=0))
        switch_layer.add_branch(ExecutorPicClick(HD_CSJNXZ, det_to=0, af_sleep=1))
        switch_layer.add_branch(ExecutorMoveRandom(min_sec=0.1, max_sec=0.3, af_sleep=3))
        switch_layer.run(ctx)

        return


if __name__ == '__main__':
    init_auto_core(1)

    # print(DAGDailyChongshengEnter().run(DNFCtx()))
    print(DAGAny2Town().run(DNFCtx()))
    # print(ExecutorChongshengBattle().run(DNFCtx()))

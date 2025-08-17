import time

from auto_easy import DAG, ExecutorPicClick, Executor, Ctx, Timeout
from biz.det_pic import *
from biz.models.ctx_dnf import DNFCtx
from biz.move.move_random import move_random
from biz.scenes import DAGAny2Town
from biz.skill.skill_mgr import get_skill_mgr
from biz.win_core import init_auto_core, biz_auto


class DAGEnterLingzhuluandou(DAG):
    def __init__(self):
        super().__init__('进入领主乱斗', retry_mode=0)

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_DJ))
        self.add_layer(ExecutorPicClick(DZ_LZLD))
        self.add_layer(ExecutorPicClick(DZ_ZDKS, det_to=10))


class ExecutorLingzhuluandouBattle(Executor):
    def __init__(self):
        super().__init__("领主乱斗战斗")

    def _hit_optional(self, ctx: Ctx) -> bool:
        mdet = biz_auto().loop_find_pics([ST_STZSZAN], min_det_num=1, to=60)
        return mdet.is_detected

    def _exec_optional(self, ctx: DNFCtx) -> bool:
        to = Timeout(220)
        get_skill_mgr(ctx).release_buff()
        while to.not_timeout() and not biz_auto().loop_find_pics(TY_QR).is_detected:
            move_random()
            # 随机移动
            battle_to = Timeout(10)
            while battle_to.not_timeout():
                get_skill_mgr(ctx).release_common_skill()
                time.sleep(0.2)
        return True


if __name__ == '__main__':
    init_auto_core(1)

    # print(DAGDailyChongshengEnter().run(DNFCtx()))
    print(DAGAny2Town().run(DNFCtx()))
    # print(ExecutorChongshengBattle().run(DNFCtx()))

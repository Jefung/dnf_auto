from auto_easy import Executor, ExecutorPicClick, ExecutorTryClickPicDisappear, Timeout, DAG, DepInfo, \
    Ctx, EmptyDAG, ExecutorTryPicClick, logger
from biz.det_pic import ST_STZSZAN, ST_ZZSQDJ, ST_FHCZ, ST_ZCTZDXC, ST_SZZFHCZAN, ST_LKDXCDQRAN, ST_TSZFHCZ, \
    ST_TSZDQRAN, ST_TSZDBCDLQJBZXS, ST_HYWSQDDJ
from biz.models.ctx_dnf import DNFCtx
from biz.move.move_random import move_random
from biz.move.wheel import get_wheel
from biz.scenes import ExecutorDep
from biz.scenes.battle.exec_move_to_goods import ExecMove2Goods, ExecGetSSGood
from biz.skill.skill_mgr import get_skill_mgr
from biz.win_core import biz_auto, init_auto_core


def random_move_good(ctx: DNFCtx):
    to = Timeout(8)
    while to.not_timeout():
        if ExecMove2Goods().hit(ctx):
            ExecMove2Goods().run(ctx)
        if ExecGetSSGood().hit(ctx):
            ExecGetSSGood().run(ctx)
        move_random()  # 随机移动
        # 长按平A
        get_skill_mgr(ctx).skill_attack.left_down()
        Timeout(3).wait_timeout()
        get_skill_mgr(ctx).skill_attack.left_up()



class ExecDXC2Town(Executor):
    def __init__(self):
        super().__init__(name='返回城镇')

    def _hit_optional(self, ctx: DNFCtx):
        ok = biz_auto().exists_pics([ST_FHCZ])
        return ok

    def _exec_optional(self, ctx: DNFCtx):
        return dxc_route_other(ctx, target_pic=ST_FHCZ)


def dxc_route_other(ctx: DNFCtx, target_pic):
    ok = ExecutorPicClick(target_pic, af_sleep=2).run(ctx)
    if not ok:
        return False

    # 没有提示有道具未捡
    if biz_auto().exists_pics([ST_ZZSQDJ]) or biz_auto().exists_pics([ST_HYWSQDDJ]):
        logger.info('提示有道具未捡')
        random_move_good(ctx)
        ExecutorPicClick(target_pic, af_sleep=2).run(ctx)

    ExecutorTryPicClick(ST_TSZDBCDLQJBZXS).run(ctx)
    ExecutorTryClickPicDisappear(ST_TSZDQRAN).run(ctx)
    return ExecutorTryClickPicDisappear(target_pic, wait_to=10).run(ctx)


class ExecDXC2DXC(Executor):
    def __init__(self):
        super().__init__(name='再次挑战')

    def _hit_optional(self, ctx: DNFCtx):
        ok = biz_auto().exists_pics([ST_ZCTZDXC])
        return ok

    def _exec_optional(self, ctx: DNFCtx):
        return dxc_route_other(ctx, target_pic=ST_ZCTZDXC)


class DAGDXC2Town(DAG):
    def __init__(self):
        super().__init__('地下城主动返回城镇', retry_mode=1)

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ST_STZSZAN, det_to=0, bf_sleep=1))
        self.add_layer(ExecutorPicClick(ST_SZZFHCZAN, af_sleep=0.8))
        self.add_layer(ExecutorPicClick(ST_LKDXCDQRAN, det_to=5))
        # self.add_layer(ExecutorPicDet(ZJM_YX, det_to=120, af_sleep=2))  # 返回到城镇后要等待一会才能继续后续操作


if __name__ == '__main__':
    init_auto_core(3)
    get_wheel()
    biz_auto().cur_yolo_name = '原始祭坛'
    print(ExecDXC2Town().run(DNFCtx()))


class ExecutorDead2Town(ExecutorDep):
    def __init__(self):
        super().__init__('死亡后返回城镇')

    @property
    def dep_info(self):
        return DepInfo(pic_includes=[ST_TSZFHCZ])

    def _exec_optional(self, ctx: Ctx) -> bool:
        dag = EmptyDAG('死亡后返回城镇')
        dag.add_layer(ExecutorPicClick(ST_TSZFHCZ, det_to=0.5, af_sleep=1))
        dag.add_layer(ExecutorPicClick(ST_TSZDQRAN, det_to=0.5))
        return dag.run(ctx)

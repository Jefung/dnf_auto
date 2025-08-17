import time

from auto_easy import logger, Ctx, Timeout, ExecutorPicClick, DAGLayerLoopSwitch, ExecutorPicDet, EmptyDAG, Executor, \
    ExecutorTryPicClick
from biz.constant import COMMON_MODEL
from biz.det_ai.detect import get_ai_result
from biz.det_pic import *
from biz.job.job_base import JobBase
from biz.models import AIItemGuidePostYD, AIItemGuidePostSanjiao
from biz.models.ctx_dnf import DNFCtx
from biz.scenes import DAGAny2Town
from biz.scenes.battle.a_exec_battle_main import ExecCommonBattle, BattleConf, ExecCommonAutoBattle
from biz.scenes.checker.check_in_town import check_in_town
from biz.scenes.role_info.exec_get_role_info import ExecGetRoleInfo
from biz.scenes.route.exec_dxc_2_any import ExecDXC2DXC
from biz.win_core import init_auto_core, biz_auto


class JobAutoUpgrade(JobBase):
    def __init__(self):
        super().__init__(name='自动升级')


    def prepare(self, ctx: DNFCtx) -> bool:
        # 保证在城镇
        if not check_in_town(ctx):
            if not DAGAny2Town().run(ctx):
                return False
            # return False

        # 校验人物信息
        if not ExecGetRoleInfo().run(ctx):
            return False
        return True

    def start(self, ctx: DNFCtx) -> bool:
        if not check_in_town(ctx):
            if not DAGAny2Town().run(ctx):
                return False

        dag = EmptyDAG('检测是否有未做任务')
        dag.add_layer(ExecutorPicClick(ZJM_RW))
        dag.add_layer(ExecutorPicClick(RW_ZX))
        dag.add_layer(ExecutorPicDet(RW_JXZ,det_to=5))
        succ = dag.run(ctx)
        DAGAny2Town().run(ctx)
        return succ


    def exec(self, ctx: DNFCtx) -> bool:
        switch_layer = DAGLayerLoopSwitch(loop_to=600, loop_sleep=0, ignore_branch_err=True)
        switch_layer.add_branch(ExecutorPicClick(WT_RCAN, det_to=0))
        switch_layer.add_branch(ExecutorPicDet(ZJM_WZXRW, det_to=0),is_finish=True)
        switch_layer.add_branch(ExecCommonAutoBattle(BattleConf(COMMON_MODEL,COMMON_MODEL,det_to=0)),is_finish=True)
        switch_layer.add_branch(ExecutorPicClick(WT_RCAN, det_to=0))
        switch_layer.add_branch(ExecutorPicClick(XZDXC_ZDKS, det_to=0))

        switch_layer.add_branch(ExecutorPicClick(ZJM_LQ, det_to=0))
        switch_layer.add_branch(ExecutorPicClick(ST_SZTSYJLZ, det_to=0,click_area_rate=(-0.4,-0.4,-0.4,-0.4)))
        switch_layer.add_branch(ExecutorPicClick(ZJM_TG, det_to=0))
        switch_layer.add_branch(ExecutorPicClick(TY_CH, det_to=0))
        switch_layer.add_branch(ExecutorPicClick(TY_QR, det_to=0))
        switch_layer.add_branch(ExecutorPicClick(TY_FH, det_to=0))
        switch_layer.add_branch(CheckMovingExec(af_sleep=2))
        switch_layer.add_branch(ExecutorPicClick(ZJM_RW, det_to=0, click_area_rate=(3,0,4,0)))
        succ = switch_layer.run(ctx)
        return succ

    def finish(self, ctx: DNFCtx) -> bool:
        return True

    def failed_handle(self, ctx: Ctx) -> bool:
        return DAGAny2Town().run(ctx)

    def need_loop(self, ctx: DNFCtx) -> bool:
        # 打开任务面板，有进行中的任务
        return True

    def quit(self, ctx: DNFCtx) -> bool:
        return DAGAny2Town().run(ctx)

class CheckMovingExec(Executor):
    def __init__(self, af_sleep=2):
        super().__init__('检查是否在移动')
        self.af_sleep = af_sleep
    def _hit_optional(self, ctx: Ctx) -> bool:
        hit1 = biz_auto().exists_pics(ZJM_ZZYD)
        hit2 = get_ai_result().check(include=[AIItemGuidePostYD,AIItemGuidePostSanjiao])
        logger.debug(f'CheckMovingExec hit1:{hit1},hit2:{hit2}')
        if hit1 or hit2:
            return True
        return False
    def _exec_optional(self, ctx: Ctx) -> bool:
        time.sleep(self.af_sleep)
        return True


class JobDailyShuatu(JobBase):
    def __init__(self,need_mx=False):
        super().__init__(name='每日刷图任务')
        self.max_loop_times = 2
        self.need_mx = need_mx


    def prepare(self, ctx: DNFCtx) -> bool:
        # 保证在城镇
        if not check_in_town(ctx):
            if not DAGAny2Town().run(ctx):
                return False

        # 校验人物信息
        if not ExecGetRoleInfo().run(ctx):
            return False
        return True

    def start(self, ctx: DNFCtx) -> bool:
        if not check_in_town(ctx):
            if not DAGAny2Town().run(ctx):
                return False
        return biz_auto().exists_pics(ZJM_MRRW)

    def need_loop(self, ctx: Ctx) -> bool:
        return self.loop_times < 2


    def exec(self, ctx: DNFCtx) -> bool:
        dag = EmptyDAG('执行每日任务',retry_mode=False)
        dag.add_layer(ExecutorPicClick(ZJM_MRRW))

        dag.add_layer(ExecutorPicDet(XZDXC_XZDXC,det_to=90))
        dag.add_layer(ExecutorTryPicClick(XZDXC_GBRSPL, det_to=3))
        if self.need_mx:
            dag.add_layer(ExecutorPicClick(XZDXC_MX))
        dag.add_layer(ExecutorPicClick(WT_RCAN))
        dag.add_layer(ExecutorTryPicClick(TY_QR))
        dag.add_layer(ExecCommonAutoBattle(BattleConf(COMMON_MODEL,COMMON_MODEL,det_to=60)))
        return dag.run(ctx)


    def finish(self, ctx: DNFCtx) -> bool:
        return DAGAny2Town().run(ctx)

    def failed_handle(self, ctx: Ctx) -> bool:
        return DAGAny2Town().run(ctx)

    def quit(self, ctx: DNFCtx) -> bool:
        return DAGAny2Town().run(ctx)


if __name__ == '__main__':
    init_auto_core(3)
    ctx = DNFCtx()
    JobDailyShuatu().run(ctx)

    # ExecutorPicClick(ZJM_RW,click_area_rate=(2,0,3,0)).run(ctx)
    # while True:
    #     time.sleep(1)
    #     print(biz_auto().find_pics(ZJM_ZZYD))
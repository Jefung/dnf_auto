from auto_easy import logger, Ctx
from auto_easy.dag.executor import ExecutorPicDet
from biz.det_pic import ZJM_YX
from biz.job.job_base import JobBase
from biz.models.ctx_dnf import DNFCtx
from biz.scenes import DAGDXC2Town, DAGAny2Town
from biz.scenes.battle.a_exec_battle_main import ExecBattleBaseFSDSYC1
from biz.scenes.checker.check_in_town import check_in_town
from biz.scenes.role_info.exec_choose_role import ExecChooseRole
from biz.scenes.role_info.exec_get_role_info import ExecGetRoleInfo
from biz.scenes.route.a_exec_route_dcx import MapRoute_FYDSYC1
from biz.win_core import init_auto_core


class JobFYDSYC1(JobBase):
    def __init__(self):
        super().__init__(name="猫卡1图")
        self.retry_times = 3

    def prepare(self, ctx: DNFCtx) -> bool:
        logger.debug('prepare....')
        if not check_in_town(ctx):
            return False
        if not ExecGetRoleInfo().run(ctx):
            return False
        return True

    def start(self, ctx: DNFCtx) -> bool:
        return MapRoute_FYDSYC1.run(ctx)

    def exec(self, ctx: DNFCtx) -> bool:
        ctx.battle_info.to_sec = 60
        return ExecBattleBaseFSDSYC1().run(ctx)

    def finish(self, ctx: DNFCtx) -> bool:
        # biz_auto().save('猫卡一图主动退出')
        ok = DAGDXC2Town().run(ctx)
        if not ok:
            return False
        return DAGAny2Town().run(ctx)

    def failed_handle(self, ctx: Ctx) -> bool:
        return DAGAny2Town().run(ctx)

    def need_loop(self, ctx: DNFCtx) -> bool:
        # TODO: 测试,模拟没有疲劳
        # TODO: 后续改为1.有疲劳就刷, 2. 最大次数
        if ExecutorPicDet('角色/疲劳0').run(ctx):
            return False
        return True

    def quit(self, ctx: DNFCtx) -> bool:
        # TODO: 返回城镇, 需要处理各种场景下异常的返回, 如正常的返回城镇/设置画面的退出

        return True


def run_fydsyc1():
    ctx = DNFCtx()
    DAGAny2Town().run(ctx)
    if ExecutorPicDet(ZJM_YX, det_to=1).run(ctx):
        ctx.dxc_info.pl_rs = True
        ok = JobFYDSYC1().run(ctx)
        if not ok:
            return

    for i in range(8, 13):
        ctx = DNFCtx()
        ctx.dxc_info.pl_rs = True
        ok = ExecChooseRole(i).run(ctx)
        if not ok:
            logger.error("切换角色失败,退出")
            break
        if not JobFYDSYC1().run(ctx):
            logger.error("刷图失败,退出")
            break


if __name__ == '__main__':
    init_auto_core(2)
    run_fydsyc1()

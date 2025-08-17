from auto_easy import logger, Ctx, ExecutorPicClick, ExecutorPicDet
from biz.constant import JOB_XDTX, DNFCC
from biz.det_pic import *
from biz.det_pic.det_pic_role import det_role_no_pl
from biz.job.job_base import JobBase
from biz.models.ctx_dnf import DNFCtx
from biz.scenes import DAGAny2Town
from biz.scenes.battle.a_exec_battle_main import BattleConf, ExecCommonBattle
from biz.scenes.checker.check_in_town import check_in_town
from biz.scenes.chongsheng.chongsheng_task import ExecutorChongshengBattle, DAGDailyChongshengEnter
from biz.scenes.pk.lingzhuluandou_task import DAGEnterLingzhuluandou, ExecutorLingzhuluandouBattle
from biz.scenes.pk.pk_award_task import DAGPKAward
from biz.scenes.role_info.exec_get_role_info import ExecGetRoleInfo
from biz.scenes.route.a_exec_route_dcx import MapRouteConf, MapRoute
from biz.scenes.route.exec_dxc_2_any import ExecDXC2DXC
from biz.scenes.route.exec_town_2_entrust import EntrustRouteConf, DAGExecEntrustRoute, DAGExecEntrustXDTX
from biz.win_core import biz_auto, init_auto_core


class JobBattleConf:
    def __init__(self,
                 name: str,
                 map_route: MapRouteConf,
                 entrust_route: EntrustRouteConf,
                 battle: BattleConf,
                 battle_to_sec=300,
                 finish_save=True,
                 retry_times=3,
                 loop_times=999,
                 auto_save_interval=0
                 ):
        self.name = name
        # 进入地下城
        self.map_route: MapRouteConf = map_route
        self.entrust_route: EntrustRouteConf = entrust_route

        self.battle: BattleConf = battle

        self.battle_to_sec = battle_to_sec
        self.finish_save = finish_save
        self.retry_times = retry_times  # 出现异常时循环次数
        self.loop_times = loop_times
        self.auto_save_interval = auto_save_interval


class JobBattleBase(JobBase):
    def __init__(self, conf: JobBattleConf):
        self.conf = conf
        super().__init__(name=conf.name)
        self.retry_times = self.conf.retry_times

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
        logger.debug(f'JobBattleBase start_init_model, {self.conf.battle.model_name}')
        biz_auto().get_model(self.conf.battle.model_name).start_init_model()
        logger.debug('JobBattleBase start_init_model success')
        ctx.job_info.loop_times = 0
        # 再次挑战
        if ExecDXC2DXC().hit(ctx):
            return ExecDXC2DXC().run(ctx)
        # 进入地下城
        # todo: 解决无法进图的问题，目前依赖异常重试三次后自动退出
        if self.conf.map_route is not None:
            return MapRoute(self.conf.map_route).run(ctx)
        if self.conf.entrust_route is not None:
            return DAGExecEntrustRoute(self.conf.entrust_route).run(ctx)
        raise Exception("JobBattleBase must need conf MapRouteConf or EntrustRouteConf")

    def exec(self, ctx: DNFCtx) -> bool:
        # todo: 确认超时配置放在哪里
        ctx.battle_info.to_sec = self.conf.battle_to_sec
        ctx.battle_info.auto_save_interval = self.conf.auto_save_interval

        return ExecCommonBattle(self.conf.battle).run(ctx)

    def finish(self, ctx: DNFCtx) -> bool:
        if self.conf.finish_save:
            biz_auto().save('{}_finish'.format(self.conf.name))
        return True

    def failed_handle(self, ctx: Ctx) -> bool:
        return DAGAny2Town().run(ctx)

    def need_loop(self, ctx: DNFCtx) -> bool:
        if det_role_no_pl():
            logger.debug('无疲劳，不循环')
            return False

        mdet = biz_auto().find_pics([ST_FHCZ, ST_ZCTZDXC])
        if mdet.check(includes=[ST_FHCZ], excludes=[ST_ZCTZDXC]):
            logger.debug('有返回按钮但是没有再次挑战（无票），不循环')
            return False

        if self.loop_times >= self.conf.loop_times:
            logger.debug('当前循环数{} >= 配置循环数{}，不循环'.format(self.loop_times, self.conf.loop_times))
            return False

        return True

    def quit(self, ctx: DNFCtx) -> bool:
        return DAGAny2Town().run(ctx)


class JobBattleChongsheng(JobBase):
    def __init__(self):
        # self.conf = conf
        super().__init__(name='重生之我在地下城')
        # self.retry_times = self.conf.retry_times

    def prepare(self, ctx: DNFCtx) -> bool:
        # 保证在城镇
        if not check_in_town(ctx):
            return False
        return True

    def start(self, ctx: DNFCtx) -> bool:
        return DAGDailyChongshengEnter().run(ctx)

    def exec(self, ctx: DNFCtx) -> bool:
        return ExecutorChongshengBattle().run(ctx)

    def finish(self, ctx: DNFCtx) -> bool:
        return DAGAny2Town().run(ctx)

    def failed_handle(self, ctx: Ctx) -> bool:
        return True

    def need_loop(self, ctx: DNFCtx) -> bool:
        if self.loop_times > 3:
            return False
        if det_role_no_pl():
            logger.debug('无疲劳，不循环')
            return False
        return True

    def quit(self, ctx: DNFCtx) -> bool:
        return DAGAny2Town().run(ctx)


class JobPKLingZhuLuandou(JobBase):
    def __init__(self):
        # self.conf = conf
        super().__init__(name='PK场领主乱斗')
        # self.loop_times = 3
        # self.retry_times = self.conf.retry_times

    def prepare(self, ctx: DNFCtx) -> bool:
        # 保证在城镇
        if not check_in_town(ctx):
            if not DAGAny2Town().run(ctx):
                return False
        # 职业检查
        if not ExecGetRoleInfo().run(ctx):
            return False
        return True

    def start(self, ctx: DNFCtx) -> bool:
        # DAGDailyChongshengEnter
        if not DAGAny2Town().run(ctx):
            return False
        return DAGEnterLingzhuluandou().run(ctx)

    def exec(self, ctx: DNFCtx) -> bool:
        return ExecutorLingzhuluandouBattle().run(ctx)

    def finish(self, ctx: DNFCtx) -> bool:
        return DAGAny2Town().run(ctx)

    def failed_handle(self, ctx: Ctx) -> bool:
        return DAGAny2Town().run(ctx)

    def need_loop(self, ctx: DNFCtx) -> bool:
        DAGPKAward().run(ctx)
        if biz_auto().find_pics(DZ_YWCQBRW).is_detected:
            logger.info('决斗任务已完成，跳出循环')
            return False

        if self.loop_times >= 6 and self.succ_times >= 3:
            return False
        return True

    def quit(self, ctx: DNFCtx) -> bool:
        if not DAGAny2Town().run(ctx):
            return False
        if self.succ_times > 0:
            DAGPKAward().run(ctx)
        return DAGAny2Town().run(ctx)


class JobXDTX(JobBase):
    def __init__(self):
        # self.conf = conf
        super().__init__(name=JOB_XDTX)
        # self.retry_times = self.conf.retry_times

    def prepare(self, ctx: DNFCtx) -> bool:
        # 保证在城镇
        if not check_in_town(ctx):
            if not DAGAny2Town().run(ctx):
                return False
            # return False

        # 校验人物信息
        # if not ExecGetRoleInfo().run(ctx):
        #     return False
        return True

    def start(self, ctx: DNFCtx) -> bool:

        ctx.job_info.loop_times = 0
        ctx.battle_info.move_to_sec = 3
        ctx.battle_info.need_get_good = False
        ctx.battle_info.to_sec = 120
        # 继续
        jx = ExecutorPicClick(XDTX_JX, af_sleep=15)
        if jx.hit(ctx):
            return jx.run(ctx)
        # 委托进图
        return DAGExecEntrustXDTX().run(ctx)

    def exec(self, ctx: DNFCtx) -> bool:
        biz_auto().get_model(JOB_XDTX).start_init_model()
        ctx.role_info.cc = DNFCC.DFT
        ctx.role_info.match_skills = []
        return ExecCommonBattle(conf=BattleConf(JOB_XDTX, JOB_XDTX)).run(ctx)

    def finish(self, ctx: DNFCtx) -> bool:
        return True

    def failed_handle(self, ctx: Ctx) -> bool:
        return DAGAny2Town().run(ctx)

    def need_loop(self, ctx: DNFCtx) -> bool:
        if ExecutorPicDet(ZJM_SZAN).hit(ctx):
            return True

        if ExecutorPicDet(XDTX_FHCZ).hit(ctx) and ExecutorPicDet(XDTX_JX).hit(ctx):
            return True
        return False

        # return ExecutorPicClick(XDTX_JX).hit(ctx)

    def quit(self, ctx: DNFCtx) -> bool:
        return DAGAny2Town().run(ctx)


if __name__ == '__main__':
    init_auto_core(2)
    ctx = DNFCtx()
    # DAGPKAward().run(ctx)
    JobXDTX().run(ctx)
    # JobBattleChongsheng().run(ctx)

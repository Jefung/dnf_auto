from auto_easy import logger, Ctx, ExecutorPicClick, ExecutorPicDet
from biz.constant import JOB_XDTX, DNFCC, JOB_XBSY, JOB_SY_BZYJS, COMMON_MODEL
from biz.det_pic import *
from biz.det_pic.det_pic_role import det_role_no_pl
from biz.job.job_base import JobBase
from biz.models.ctx_dnf import DNFCtx
from biz.scenes import DAGAny2Town, DXCLevel
from biz.scenes.battle.a_exec_battle_main import BattleConf, ExecCommonBattle, ExecCommonAutoBattle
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

        return ExecCommonAutoBattle(self.conf.battle).run(ctx)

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

role_job_sy_bzyjs = JobBattleBase(JobBattleConf(
    name=JOB_SY_BZYJS,
    map_route=None,
    entrust_route=EntrustRouteConf(WT_RCDXC,WT_SYBZYJS),
    battle=BattleConf(
        name=JOB_SY_BZYJS,
        model_name=COMMON_MODEL,
    ),
    loop_times=30,
    auto_save_interval=0
))


role_job_sy_ktlslb = JobBattleBase(JobBattleConf(
    name=JOB_SY_BZYJS,
    map_route=MapRouteConf(
        DT_YJZCTJ, DT_YJBZXBWFDD, DT_EJBZWFDD, DT_4KTLSLB,
        DXCLevel.Level1, XZDXC_KTLSLB, XZDXC_KTLSLB5,
        town_outdoor=ZJM_WFDDMK,
        pic_mouse_move=XZDXC_KTLSLB1
    ),
    entrust_route=None,
    battle=BattleConf(
        name=JOB_SY_BZYJS,
        model_name=COMMON_MODEL,
    ),
    loop_times=20,
    auto_save_interval=0
))

if __name__ == '__main__':
    init_auto_core(2)
    ctx = DNFCtx()
    # ctx.dxc_info.pl_rs = False
    # DAGPKAward().run(ctx)
    role_job_sy_ktlslb.run(ctx)
    # JobBattleChongsheng().run(ctx)

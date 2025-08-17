from biz.constant import JOB_NYPL, JOB_WXJT, JOB_ADGD, JOB_DGSYS, JOB_YHDT, JOB_YFZC, JOB_XBSY, JOB_HSDD
from biz.det_pic import *
from biz.job_v2.role_job_battle_base import JobBattleBase, JobBattleConf
from biz.models.ctx_dnf import DNFCtx
from biz.scenes import DXCLevel
from biz.scenes.battle.a_exec_battle_main import BattleConf
from biz.scenes.route.a_exec_route_dcx import MapRouteConf
from biz.scenes.route.exec_town_2_entrust import EntrustRouteConf
from biz.win_core import init_auto_core

role_job_wxjt = JobBattleBase(JobBattleConf(
    name=JOB_WXJT,
    map_route=None,
    entrust_route=EntrustRouteConf(WT_TS, WT_YSJT),
    battle=BattleConf(
        name=JOB_WXJT,
        model_name=JOB_WXJT,
    ),
    loop_times=99,
))

role_job_adgd = JobBattleBase(JobBattleConf(
    name=JOB_ADGD,
    map_route=MapRouteConf(
        DT_YJZCTJ, DT_YJBZXBWFDD, DT_EJBZWFDD,'',
        DXCLevel.Level3, XZDXC_JZADGD, XZDXC_JZADGD1,
        town_outdoor=ZJM_WFDDMK
    ),
    entrust_route=None,
    battle=BattleConf(
        name=JOB_ADGD,
        model_name=JOB_ADGD,
    ),
))

# role_job_fsdsyc1 = JobBattleBase(JobBattleConf(
#     name=JOB_SFDSYC1,
#     map_route=MapRouteConf(
#             DT_YJZCALDDL, DT_YJBZBEMEGGBB, DT_EJBZLL,
#             DXCLevel.Level1, XZDXC_FYDSYC, XZDXC_FYDSYC1T,
#             town_outdoor=ZJM_LLMK
#         ),
#     entrust_route=None,
#     battle=BattleConf(
#         name=JOB_SFDSYC1,
#         model_name=JOB_SFDSYC1,
#         max_room_number=1, # 只刷一图
#     ),
# ))

role_job_nypl = JobBattleBase(JobBattleConf(
    name=JOB_NYPL,
    map_route=None,
    entrust_route=EntrustRouteConf(WT_ZCDXC, WT_NYPL),
    battle=BattleConf(
        name=JOB_NYPL,
        model_name=JOB_NYPL,
    ),
    loop_times=1,
))

role_job_dgsys = JobBattleBase(JobBattleConf(
    name=JOB_DGSYS,
    map_route=None,
    entrust_route=EntrustRouteConf(WT_ZCDXC, WT_JFZC),
    battle=BattleConf(
        name=JOB_DGSYS,
        model_name=JOB_DGSYS,
    ),
    loop_times=1,
))

role_job_yhdt = JobBattleBase(JobBattleConf(
    name=JOB_YHDT,
    map_route=None,
    entrust_route=EntrustRouteConf(WT_ZCDXC, WT_YHDT),
    battle=BattleConf(
        name=JOB_YHDT,
        model_name=JOB_YHDT,
    ),
    loop_times=1,
))

role_job_jfzc = JobBattleBase(JobBattleConf(
    name=JOB_YFZC,
    map_route=None,
    entrust_route=EntrustRouteConf(WT_ZCDXC, WT_JFZC),
    battle=BattleConf(
        name=JOB_YFZC,
        model_name=JOB_YFZC,
    ),
    loop_times=1,
))

role_job_xbsy = JobBattleBase(JobBattleConf(
    name=JOB_XBSY,
    map_route=None,
    entrust_route=EntrustRouteConf(WT_TS, WT_XBSY, choose_times=999),
    battle=BattleConf(
        name=JOB_XBSY,
        model_name=JOB_XBSY,
    ),
    loop_times=1,
    auto_save_interval=0
))

role_job_hsdd = JobBattleBase(JobBattleConf(
    name=JOB_HSDD,
    map_route=None,
    entrust_route=EntrustRouteConf(WT_TS, WT_HSDD),
    battle=BattleConf(
        name=JOB_HSDD,
        model_name=JOB_HSDD,
    ),
    loop_times=99,
    auto_save_interval=0
))

role_job_hsdd_2times = JobBattleBase(JobBattleConf(
    name=JOB_HSDD,
    map_route=None,
    entrust_route=EntrustRouteConf(WT_TS, WT_HSDD),
    battle=BattleConf(
        name=JOB_HSDD,
        model_name=JOB_HSDD,
    ),
    loop_times=5,
    auto_save_interval=0
))

if __name__ == '__main__':
    init_auto_core(2)
    ctx = DNFCtx()
    role_job_wxjt.run(ctx)

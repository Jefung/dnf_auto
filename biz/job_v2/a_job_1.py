from auto_easy import DAGLayerLoopSwitch, ExecutorPicClick, ExecutorPicDet
from biz.constant import COMMON_MODEL
from biz.det_pic import *
from biz.job_v2.daily_job import daily_job_at_6, multi_job_bzyjs, multi_job_finish_zhuxian, daily_job
from biz.job_v2.role_job_auto_job import JobAutoUpgrade, JobDailyShuatu
from biz.job_v2.role_job_battle_base_v2 import role_job_sy_bzyjs
from biz.models.ctx_dnf import DNFCtx
from biz.scenes.battle.a_exec_battle_main import ExecCommonAutoBattle, BattleConf
from biz.win_core import init_auto_core

if __name__ == '__main__':
    init_auto_core(1)
    ctx = DNFCtx()
    # JobDailyShuatu().run(ctx)
    # multi_job_bzyjs()
    # multi_job_finish_zhuxian()
    daily_job_at_6()
    # daily_job()
    # JobDailyShuatu(need_mx=True).run(ctx)
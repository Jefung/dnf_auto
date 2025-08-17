import random

from auto_easy import logger
from biz.job.job_fsdsyc1 import JobFYDSYC1
from biz.job_v2.role_job_auto_job import JobAutoUpgrade, JobDailyShuatu
from biz.job_v2.role_job_battle_base import JobPKLingZhuLuandou
from biz.job_v2.role_job_battle_base_v2 import role_job_sy_ktlslb, role_job_sy_bzyjs
from biz.job_v2.role_job_battle_instance import role_job_jfzc, role_job_yhdt, role_job_dgsys, role_job_nypl, \
    role_job_wxjt, role_job_adgd, role_job_xbsy, role_job_hsdd_2times
from biz.models.ctx_dnf import DNFCtx
from biz.scenes import DAGAny2Town
from biz.scenes.backpack.exec_move_goods import DAGStoreGoods, DagAutoMakeBZYJSMenPiao
from biz.scenes.daily_task.a_daily_task import DAGDailyTaskMaster, DAGDailyTaskSecond, DAGDailyTaskCommon
from biz.scenes.daily_task.activity_task import DAGGetPL10
from biz.scenes.daily_task.finish_renwu_task import DAGFinishRenwu, DAGFinishZhuxian
from biz.scenes.daily_task.maoxian_award_task import DAGMaoxianAward
from biz.scenes.role_info.exec_choose_role_v2 import change_role_and_proc, ExecChooseRoleV2
from biz.win_core import init_auto_core


def get_adjusted_weekday():
    """
    获取调整后的星期几（1-7对应周一到周日）
    规则：早上6点前算前一天的星期数
    """
    now = datetime.now()

    # 如果当前时间在6点前，则减去1天
    if now.hour < 6:
        adjusted_date = now - timedelta(days=1)
    else:
        adjusted_date = now

    # 返回1-7的数字（isoweekday()周一=1, 周日=7）
    return adjusted_date.isoweekday()


def week_multi_job():
    def f(ctx: DNFCtx):
        jobs = [
            role_job_jfzc,
            role_job_yhdt,
            role_job_dgsys,
            role_job_nypl,

        ]
        # if ctx.role_info.sn != 0:
        #     jobs.append(DAGStoreGoods())

        # ctx.battle_info.auto_save_interval = 5
        for job in jobs:
            ok = job.run(ctx)
            if not ok:
                logger.error("单job执行失败,退出")
        return True

    ok = change_role_and_proc(1, 5, f, need_pl=True)
    if not ok:
        logger.error('周常任务执行识别')


def daily_job():
    # if get_adjusted_weekday() == 3:
    #     logger.info("周三，开始执行周级别任务")
    #     week_multi_job()

    def f(ctx: DNFCtx):
        start = time.time()
        ctx.dxc_info.jy = True
        # ctx.dxc_info.pl_rs = True
        logger.info("准备开始执行第{}位角色任务".format(ctx.role_info.sn))

        if 1 <= ctx.role_info.sn <= 2:
            JobDailyShuatu(need_mx=True).run(ctx)
            role_job_sy_bzyjs.run(ctx)
            DAGDailyTaskMaster().run(ctx)

        if 3 <= ctx.role_info.sn <= 5:
            # JobAutoUpgrade().run(ctx)
            JobDailyShuatu().run(ctx)
            role_job_sy_bzyjs.run(ctx)
            # role_job_sy_ktlslb.run(ctx)
            DAGDailyTaskSecond().run(ctx)

        if 6 <= ctx.role_info.sn:
            ctx.dxc_info.pl_rs = True
            role_job_sy_bzyjs.run(ctx)
            # role_job_sy_ktlslb.run(ctx)
            JobFYDSYC1().run(ctx)
            DAGDailyTaskCommon().run(ctx)
        return True

    for i in range(5):
        # ok = change_role_and_proc(1, 16, f, need_pl=True)
        ok = change_role_and_proc(1, 18, f, need_pl=True)
        if not ok:
            logger.error(f'第{i}次执行账号任务，成功')
        else:
            logger.info(f'第{i}次执行账号任务，失败')

    ctx = DNFCtx()
    ctx.role_info.sn = 1
    ExecChooseRoleV2(need_reset=True, need_pl=False).run(ctx)


import time
from datetime import datetime, timedelta


def execute_daily_at_6(f):
    # 第一次调用时立马执行f
    logger.info('第一次执行')
    f()
    last_execution = datetime.now()

    while True:
        now = datetime.now()
        logger.info('判断是否执行：{}'.format(now.strftime('%Y-%m-%d %H:%M:%S')))
        # 判断上次执行是否在今天6点前，以及现在是否是6点后
        if last_execution < now.replace(hour=6, minute=0, second=0, microsecond=0) and now.hour >= 6:
            logger.info('开始每天定期执行')
            f()
            last_execution = now

        # 每分钟检查一次
        time.sleep(random.randint(1, 60) * 60)


def multi_job_finish():
    logger.info("所有角色外传任务跳过")

    def f(ctx: DNFCtx):
        DAGFinishRenwu().run(ctx)
        return True

    ok = change_role_and_proc(1, 14, f, need_pl=False)
    if not ok:
        logger.error('全部任务执行失败')
    else:
        logger.info('全部任务执行成功')


def multi_job_maoxian_award():
    logger.info("所有角色领取冒险奖励")

    def f(ctx: DNFCtx):
        DAGMaoxianAward().run(ctx)
        return True

    ok = change_role_and_proc(1, 14, f, need_pl=False)
    if not ok:
        logger.error('全部任务执行失败')
    else:
        logger.info('全部任务执行成功')

def multi_job_finish_renwu():
    logger.info("所有角色完成任务")

    def f(ctx: DNFCtx):
        DAGFinishRenwu().run(ctx)
        return True

    ok = change_role_and_proc(1, 16, f, need_pl=False)
    if not ok:
        logger.error('全部任务执行失败')
    else:
        logger.info('全部任务执行成功')

def multi_job_finish_zhuxian():
    logger.info("所有角色执行主线任务")

    def f(ctx: DNFCtx):
        JobAutoUpgrade().run(ctx)
        DAGAny2Town().run(ctx)
        DAGFinishRenwu().run(ctx)

        return True

    ok = change_role_and_proc(1, 16, f, need_pl=False)
    if not ok:
        logger.error('全部任务执行失败')
    else:
        logger.info('全部任务执行成功')

def multi_job_bzyjs():
    def f(ctx: DNFCtx):
        # ctx.battle_info.auto_save_interval = 5
        role_job_sy_bzyjs.run(ctx)
        # DAGDailyTaskMaster().run(ctx)
        return True

    ok = change_role_and_proc(1, 16, f, need_pl=True)
    if not ok:
        logger.error('全部任务执行失败')
    else:
        logger.info('全部任务执行成功')

def multi_make_menpiao():
    def f(ctx: DNFCtx):
        # ctx.battle_info.auto_save_interval = 5
        DagAutoMakeBZYJSMenPiao().run(ctx)
        # DAGDailyTaskMaster().run(ctx)
        return True

    ok = change_role_and_proc(2, 5, f, need_pl=False)
    if not ok:
        logger.error('全部任务执行失败')
    else:
        logger.info('全部任务执行成功')





def daily_job_at_6():
    # daily_job()
    execute_daily_at_6(daily_job)
    # daily_job()


if __name__ == '__main__':
    init_auto_core(3)
    multi_make_menpiao()
    # DAGDailyTaskMaster().run(DNFCtx())

# 普通攻击、轮盘锁定
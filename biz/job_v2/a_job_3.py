from biz.job_v2.daily_job import daily_job_at_6, multi_job_finish_renwu, multi_job_finish_zhuxian, daily_job
from biz.job_v2.role_job_auto_job import JobDailyShuatu
from biz.models.ctx_dnf import DNFCtx
from biz.win_core import init_auto_core

if __name__ == '__main__':
    init_auto_core(3)
    daily_job_at_6()
    # daily_job()
    # JobDailyShuatu(need_mx=True).run(DNFCtx())
    # multi_job_finish_zhuxian()



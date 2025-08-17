from biz.job_v2.daily_job import daily_job_at_6, multi_job_bzyjs, multi_job_finish_renwu, multi_job_finish_zhuxian, \
    daily_job
from biz.win_core import init_auto_core

if __name__ == '__main__':
    init_auto_core(2)
    # multi_job_bzyjs()
    # multi_job_finish_zhuxian()
    daily_job_at_6()
    # daily_job()

import time
from abc import ABC, abstractmethod

from auto_easy.models.ctx import Ctx
from auto_easy.utils import logger
from biz.models.ctx_dnf import JobInfo


class JobBase(ABC):
    def __init__(self, name):
        self.name = name
        self.job_info = JobInfo()
        self.job_info.name = self.name
        self.loop_times = 0
        self.max_loop_times = 99999
        self.succ_times = 0
        self.retry_times = 0

    @abstractmethod
    def prepare(self, ctx: Ctx) -> bool:
        pass

    @abstractmethod
    def start(self, ctx: Ctx) -> bool:
        pass

    @abstractmethod
    def exec(self, ctx: Ctx) -> bool:
        pass

    @abstractmethod
    def finish(self, ctx: Ctx) -> bool:
        pass

    def failed_handle(self, ctx: Ctx) -> bool:
        return True

    def need_loop(self, ctx: Ctx) -> bool:
        return self.loop_times < 1

    @abstractmethod
    def quit(self, ctx: Ctx) -> bool:
        pass



    def run(self, ctx: Ctx) -> bool:
        # 执行流程 prepare -> [ need_loop -> start -> run -> finish ] -> quit
        name = self.name
        logger.info(f'[任务] 开始运行任务: {name}')

        def _run() -> str:
            logger.info(f'[任务-{name}] 开始阶段启动')
            if not self.start(ctx):
                logger.error(f'[任务-{name}] 开始阶段失败，结束本轮循环')
                return 'start'

            logger.info(f'[任务-{name}] 执行阶段启动')
            if not self.exec(ctx):
                logger.error(f'[任务-{name}] 执行阶段失败，结束本轮循环')
                return 'exec'

            logger.info(f'[任务-{name}] 结束阶段启动')
            if not self.finish(ctx):
                logger.error(f'[任务-{name}] 结束阶段失败，结束本轮循环')
                return 'finish'

            return ''

        if not self.prepare(ctx):
            logger.error(f'[任务-{name}] 准备阶段失败，结束任务')
            return False

        cost_list = []
        failed_times = 0

        run_succ = True
        self.loop_times = 0
        while self.need_loop(ctx) and self.loop_times <= self.max_loop_times:
            time_start = time.time()
            self.loop_times += 1
            times = self.loop_times
            self.job_info.loop_times = times
            logger.info(f'[任务-{name}] 开始第{times}次循环, 成功循环{self.succ_times}次')

            failed_stage = _run()

            cost = time.time() - time_start
            cost_list.append(cost)
            logger.info(
                f'本次循环耗时: {cost:.3f}s, 平均耗时: {sum(cost_list) / len(cost_list):.3f}s, 执行结果: 失败阶段({failed_stage})')

            if failed_stage == '':
                self.succ_times += 1

            if failed_stage == 'exec' and failed_times < self.retry_times:
                failed_times += 1
                ok = self.failed_handle(ctx)
                if not ok:
                    logger.error(f'[任务-{name}] 异常处理阶段失败，结束任务')
                    run_succ = False
                    break
                else:
                    logger.warning(f'[任务-{name}] 异常处理阶段完成，开始下一轮循环')
                    continue

            if failed_stage != '':
                run_succ = False
                break

        job_info = '累计循环0次'
        if len(cost_list) > 0:
            job_info = f'累计循环{len(cost_list)}次, 平均耗时: {sum(cost_list) / len(cost_list):.3f}s, 耗时详情：{cost_list}'

        if run_succ:
            logger.info((f'[任务-{name}] 任务成功执行，判断不循环, 执行退出. {job_info}'))
        else:
            logger.info((f'[任务-{name}] 任务执行异常. {job_info}'))

        if not self.quit(ctx):
            logger.error(f'[任务-{name}] 退出阶段失败，结束任务')
            return False

        return True

import time

from auto_easy import Direction, set_env, DepInfo
from auto_easy.dag.executor import Executor, ExecutorPicDet
from auto_easy.models.ctx import Ctx
from biz.det_ai.detect import get_ai_result
from biz.models.ctx_dnf import DNFCtx
from biz.move.wheel import get_wheel
from biz.win_core import biz_auto


class ExecutorMove(Executor):
    def __init__(self, d: Direction, dis=200):
        super().__init__(name=f'移动({d.value}-{dis})')
        self.direction = d
        self.dis = dis

    def _exec_optional(self, ctx: Ctx) -> bool:
        if self.direction == Direction.RIGHT:
            get_wheel().move_right(self.dis)
            return True
        if self.direction == Direction.LEFT:
            get_wheel().move_left(self.dis)
            return True

        raise Exception('only support right/left direction')
        return True


if __name__ == '__main__':
    set_env('window_prefix', 'Phone-VB')
    start = time.time()
    ok = ExecutorPicDet('角色/疲劳0', af_sleep=2).run(DNFCtx())
    print(ok)
    print(time.time() - start)
    # ok = ExecutorPicTFSwitch(XZDXC_HDKJYK,XZDXC_HDKJYG,False).run(DNFCtx())
    # print(ok)


class ExecutorDep(Executor):
    def __init__(self, name, print_hit_false=True):
        super().__init__(name=name)
        self._dep_info = DepInfo()

    @property
    def dep_info(self):
        return self._dep_info

    def _hit_optional(self, ctx: Ctx) -> bool:
        if len(self.dep_info.ai_includes) > 0 or len(self.dep_info.ai_excludes) > 0:
            # 优先复用10ms内检测结果
            ai_det = ctx.ai_det
            if time.time() - ai_det.create_ts > 0.10:
                # logger.debug(f'无法复用AI结果:{time.time() - ai_det.create_ts}')
                ai_det = get_ai_result()
            if not ai_det.check(include=self.dep_info.ai_includes, exclude=self.dep_info.ai_excludes):
                return False

        if len(self.dep_info.pic_includes) > 0 or len(self.dep_info.pic_excludes) > 0:
            # pic_det = ctx.pic_det
            pics = self.dep_info.pic_includes + self.dep_info.pic_excludes
            # 优先复用10ms内检测结果
            # if time.time() - pic_det.create_ts > 0.1 or not pic_det.exists_inputs(pics):
            # logger.debug(f'无法复用Pic结果: {time.time() - pic_det.create_ts},{pic_det.exists_inputs(pics)}')

            # get_windal_mgr().capture_with_time('背包金库检测异常')
            # logger.debug(pic_det.print_exists_results())
            pic_det = biz_auto().find_pics_simple(pics)

            if len(self.dep_info.pic_includes) > 0:
                if not pic_det.check(includes=self.dep_info.pic_includes):
                    return False
            if len(self.dep_info.pic_excludes) > 0:
                if not pic_det.check(excludes=self.dep_info.pic_excludes):
                    return False
        return True


class ExecutorDepEmpty(ExecutorDep):
    def __init__(self):
        super().__init__("空执行器")

    def _exec_optional(self, ctx: Ctx) -> bool:
        return True

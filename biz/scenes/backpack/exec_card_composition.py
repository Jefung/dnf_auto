import time

from auto_easy import logger, set_env
from auto_easy.dag.executor import Executor, ExecutorTryPicClick, ExecutorPicTFSwitch
from biz.det_pic import BB_KPXY, BB_KPZKJT, BB_KP2GYX, BB_KPHCKY, BB_KP2GWX, BB_KPHCDJGB, BB_KPHCTSBZXS, BB_KPHCTSQR
from biz.models.ctx_dnf import DNFCtx
from biz.win_core import biz_auto


class ExecCardComposition(Executor):
    def __init__(self):
        super().__init__('卡片合成')

    def exec(self, ctx: DNFCtx):
        mdet = biz_auto().find_pics_simple([BB_KPXY, BB_KPZKJT])
        if not mdet.check(includes=[BB_KPXY, BB_KPZKJT]):
            logger.error('识别不到稀有卡片和箭头')
            return False
        p1 = mdet.get(BB_KPXY).box.get_mid_point()
        p2 = mdet.get(BB_KPZKJT).box.get_mid_point()
        if not (abs(p1.y - p2.y) < 12):
            biz_auto().left_click_in_box(mdet.get(BB_KPXY).box, af_sleep=0.5)

        if not ExecutorPicTFSwitch(BB_KP2GYX, BB_KP2GWX, True).run(ctx):
            logger.error('卡片选择两张合成失败')
            return False

        i = 0
        while i < 50:
            i += 1
            mdet = biz_auto().find_pics_simple([BB_KPHCKY])
            if not mdet.is_detected:
                logger.info('没有卡片需要合成')
                break
            click_box = mdet.box
            biz_auto().left_click_in_box(click_box, af_sleep=0.5)
            if not ExecutorTryPicClick(BB_KPHCTSBZXS, det_to=0.1).run(ctx):
                logger.error('卡片合成提示处理失败')

            if not ExecutorTryPicClick(BB_KPHCTSQR, det_to=0.1).run(ctx):
                logger.error('卡片合成提示处理失败')

            time.sleep(1)
            for i in range(3):
                mdet = biz_auto().find_pics_simple(BB_KPHCDJGB)
                if not mdet.is_detected:
                    # logger.error('没有弹窗卡片')
                    break
                biz_auto().left_click_in_box(click_box, af_sleep=0.5)
                # time.sleep(1)

        return True


if __name__ == '__main__':
    set_env('window_prefix', 'Phone-9a')

    ok = ExecCardComposition().run(DNFCtx())
    print(ok)

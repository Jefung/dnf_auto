from auto_easy import DAG, ExecutorPicClick, Ctx, ExecutorPicTFSwitch, ExecutorTryPicClick
from biz.det_pic import TY_QR, BB_DJYX, BB_DJWX, BB_KPYX, BB_KPWX, \
    BB_HC, BB_KP2GYX, BB_KP2GWX, BB_KPHCKY, ZJM_BB, BB_HZYX, BB_HZWX, BB_KSHC
from biz.models.ctx_dnf import DNFCtx
from biz.win_core import init_auto_core


class SubDAGKPMerge(DAG):
    def __init__(self):
        super().__init__('卡片合成')

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_BB, af_sleep=2))

        self.add_layer(ExecutorPicTFSwitch(BB_DJYX, BB_DJWX, True))
        self.add_layer(ExecutorPicTFSwitch(BB_KPYX, BB_KPWX, True))
        self.add_layer(ExecutorTryPicClick(BB_HC))
        self.add_layer(ExecutorPicTFSwitch(BB_KP2GYX, BB_KP2GWX, True))
        self.add_layer(ExecutorTryPicClick(BB_KPHCKY, bf_sleep=2, af_sleep=2))
        self.add_layer(ExecutorTryPicClick(TY_QR, af_sleep=3))
        # self.add_layer(ExecutorPicClickAndWaitDisappear(TY_CH))
        # self.add_layer(ExecutorPicClick(TY_FH,bf_sleep=2))
        #
        # self.add_layer(ExecutorPicClickAndWaitDisappear(TY_FH))


class SubDAGHuizhangMerge(DAG):
    def __init__(self):
        super().__init__('徽章合成')

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_BB, af_sleep=2))

        self.add_layer(ExecutorPicTFSwitch(BB_DJYX, BB_DJWX, True))
        self.add_layer(ExecutorPicTFSwitch(BB_HZYX, BB_HZWX, True))
        self.add_layer(ExecutorTryPicClick(BB_HC))
        self.add_layer(ExecutorTryPicClick(BB_KSHC, det_to=5))
        self.add_layer(ExecutorTryPicClick(TY_QR, af_sleep=3))
        # self.add_layer(ExecutorPicClickAndWaitDisappear(TY_CH))
        # self.add_layer(ExecutorPicClick(TY_FH))
        #
        # self.add_layer(ExecutorPicClickAndWaitDisappear(TY_FH))


if __name__ == '__main__':
    init_auto_core(3)
    dag = SubDAGHuizhangMerge()
    print(dag.run(Ctx()))

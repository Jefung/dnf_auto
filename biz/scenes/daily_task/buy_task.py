from auto_easy import DAG, ExecutorPicClick, Ctx, ExecutorPicTFSwitch, ExecutorTryPicClick, \
    ExecutorTryClickPicDisappear, ExecutorPicDetAndMouseMove
from biz.det_pic import *
from biz.models.ctx_dnf import DNFCtx
from biz.win_core import init_auto_core


class DAGBuyTaila(DAG):
    def __init__(self, hit_to=1.0):
        self.hit_to = hit_to
        super().__init__('1000币兑换泰拉', retry_mode=0)

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_DHSD))
        self.add_layer(ExecutorPicClick(DHSD_HDSD))

        self.add_layer(ExecutorPicClick(HDSD_TL1000WG, bf_sleep=2))  # 允许该层退出
        self.add_layer(ExecutorTryClickPicDisappear(HDSD_GMAN, det_to=3))


class DAGBuyStar(DAG):
    def __init__(self):
        super().__init__('购买特别关注')

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_SC))
        self.add_layer(ExecutorPicDetAndMouseMove(SC_DJ,200,down=True,det_to=5))
        self.add_layer(ExecutorPicTFSwitch(SC_TBGZYX, SC_TBGZWX, True))
        self.add_layer(ExecutorTryPicClick(SC_GM, af_sleep=3))
        self.add_layer(ExecutorTryPicClick(TY_QR))


class DAGBuyFuhuobi(DAG):
    def __init__(self):
        super().__init__('购买免费复活币')

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_SC))
        self.add_layer(ExecutorPicClick(SC_DJ))
        self.add_layer(ExecutorPicClick(SC_HFP))
        self.add_layer(ExecutorPicClick(SC_MFFHB))
        self.add_layer(ExecutorPicClick(SC_GM))


class DAGBuyWuse(DAG):
    def __init__(self):
        super().__init__('购买无色小晶体')

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_SC))
        self.add_layer(ExecutorPicClick(SC_DJ))
        self.add_layer(ExecutorPicClick(SC_HFP))
        self.add_layer(ExecutorPicClick(SC_WSXJK))
        self.add_layer(ExecutorPicClick(SC_ZD))
        self.add_layer(ExecutorPicClick(SC_GM))


class DAGBuyJDC(DAG):
    def __init__(self):
        super().__init__('购买决斗场品级调整箱')

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_MXSD))
        self.add_layer(ExecutorPicClick(DHSD_JDCSD))
        self.add_layer(ExecutorPicClick(DHSD_DJ))
        self.add_layer(ExecutorPicClick(DHSD_XHP))
        self.add_layer(ExecutorPicClick(DHSD_ZBPJTZX))
        self.add_layer(ExecutorPicClick(SC_ZD))
        self.add_layer(ExecutorPicClick(SC_GM))


if __name__ == '__main__':
    init_auto_core(1)
    print(DAGBuyJDC().run(Ctx()))

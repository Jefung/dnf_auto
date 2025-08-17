from auto_easy import DAG, ExecutorPicClick, Ctx, ExecutorTryPicClick, LayerConf
from biz.det_pic import *
from biz.models.ctx_dnf import DNFCtx
from biz.win_core import init_auto_core


class DAGRichengTask(DAG):

    def __init__(self, hit_to=1.0):
        self.hit_to = hit_to
        super().__init__('每日速通任务', retry_mode=0)

    #
    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_RCB, af_sleep=2))
        # self.add_layer(ExecutorPicClick(RCB_XRXGWX, click_area_rate=(0.97, 0, 1, 0.03)), conf=LayerConf(skip_err=True))
        self.add_layer(ExecutorTryPicClick(RCB_ST, bf_sleep=2, af_sleep=2))
        self.add_layer(ExecutorTryPicClick(TY_QR))



class DAGSutongGBL(DAG):
    def __init__(self):
        super().__init__('哥布林速通')

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_WT))
        self.add_layer(ExecutorPicClick(WT_RCDXC,det_to=10))
        self.add_layer(ExecutorPicClick(WT_GBLDMMBK))
        self.add_layer(ExecutorPicClick(WT_ST))
        self.add_layer(ExecutorPicClick(TY_QR))


if __name__ == '__main__':
    init_auto_core(3)
    print(DAGSutongGBL().run(Ctx()))

from auto_easy import DAG, ExecutorPicClick, ExecutorTryPicClick
from biz.det_pic import *
from biz.models.ctx_dnf import DNFCtx
from biz.win_core import init_auto_core


class DAGGetJueSeMail(DAG):
    def __init__(self):
        # self.hit_to = hit_to
        super().__init__('领取角色邮件', retry_mode=0)

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_YX))
        self.add_layer(ExecutorTryPicClick(YX_LQQBWP, det_to=3))
        self.add_layer(ExecutorTryPicClick(TY_QR, det_to=3, af_sleep=3))
        self.add_layer(ExecutorTryPicClick(YX_SCYDYJ, det_to=3))
        self.add_layer(ExecutorTryPicClick(TY_QR, det_to=3))


class DAGGetMXTMail(DAG):
    def __init__(self):
        # self.hit_to = hit_to
        super().__init__('领取冒险团邮件', retry_mode=0)

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_YX))
        self.add_layer(ExecutorPicClick(YX_MXTYJ, af_sleep=3))
        self.add_layer(ExecutorTryPicClick(YX_LQQBWP, det_to=3))
        self.add_layer(ExecutorTryPicClick(TY_QR, det_to=3, af_sleep=3))
        self.add_layer(ExecutorTryPicClick(YX_SCYDYJ, det_to=3))
        self.add_layer(ExecutorTryPicClick(TY_QR, det_to=3))


if __name__ == '__main__':
    init_auto_core(2)
    print(DAGGetMXTMail().run(DNFCtx()))
    # print(DAGDailyHunDunMXJ().run(DNFCtx()))
    # ExecutorPicDetAndMouseMove(HD_QDHD,200).run(DNFCtx())

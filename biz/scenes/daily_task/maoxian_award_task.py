from auto_easy import DAG, ExecutorPicClick, Ctx, ExecutorTryPicClick
from biz.det_pic import *
from biz.models.ctx_dnf import DNFCtx
from biz.win_core import init_auto_core


class DAGMaoxianAward(DAG):
    def __init__(self):
        super().__init__('冒险奖励领取', retry_mode=False)

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_MX))
        self.add_layer(ExecutorPicClick(ZJM_MXJL))
        self.add_layer(ExecutorTryPicClick(MXJL_MXYS))

        pics = [
            MXJL_GLZS,
            MXJL_WNXS,
            MXJL_AFLY,
            MXJL_NYPL,
            MXJL_LL,
            MXJL_NSME,
            MXJL_MLZYS,
            MXJL_ATBLXG,
            MXJL_HSLC,
            MXJL_WFDD,
        ]
        for pic in pics:
            self.add_layer(ExecutorPicClick(pic))
            self.add_layer(ExecutorTryPicClick(MXJL_YJLQ, af_sleep=1))
            self.add_layer(ExecutorTryPicClick(TY_QR, det_to=3))

        # self.add_layer(ExecutorPicClick(RW_ZDWC))
        # self.add_layer(ExecutorPicClick(RW_WCGQDRW))
        # self.add_layer(ExecutorPicClick(RW_ZDWC))
        # self.add_layer(ExecutorPicClick(RW_WCGQDRW))
        # self.add_layer(ExecutorPicClick(RW_ZDWC))
        # self.add_layer(ExecutorPicClick(RW_WCGQDRW))
        # self.add_layer(ExecutorPicClick(RW_ZDWC))


if __name__ == '__main__':
    init_auto_core(1)
    print(DAGMaoxianAward().run(Ctx()))

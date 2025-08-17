from auto_easy import DAG, ExecutorPicClick, Ctx
from biz.det_pic import *
from biz.models.ctx_dnf import DNFCtx
from biz.win_core import init_auto_core


class DAGPKAward(DAG):
    def __init__(self):
        super().__init__('PK奖励领取', retry_mode=False)

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_DJ))
        self.add_layer(ExecutorPicClick(DZ_JDRW))
        self.add_layer(ExecutorPicClick(TY_YJLQ))
        self.add_layer(ExecutorPicClick(TY_QR))


if __name__ == '__main__':
    init_auto_core(1)
    print(DAGPKAward().run(Ctx()))

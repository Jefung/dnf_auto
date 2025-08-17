from auto_easy import DAG, ExecutorPicClick, ExecutorPicClickAndWaitDisappear, ExecutorTryPicClick, \
    ExecutorTryClickPicDisappear
from biz.det_pic import *
from biz.models.ctx_dnf import DNFCtx
from biz.scenes.backpack.exec_backpack_origianize import ExecutorZBOption
from biz.win_core import init_auto_core


class DAGPetDecompEquipment(DAG):
    def __init__(self):
        super().__init__(name='宠物装备分解')

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_DZ))
        self.add_layer(ExecutorPicClickAndWaitDisappear(ZJM_CW))
        self.add_layer(ExecutorPicClick(CW_CWZB, det_to=5))
        self.add_layer(ExecutorPicClick(CW_JRFJ, det_to=5))

        self.add_layer(ExecutorZBOption(
            [
                True,
                True,
                False,
                False,
                False,
            ]
        ))

        self.add_layer(ExecutorTryPicClick(CW_FJAN, det_to=1))
        self.add_layer(ExecutorTryClickPicDisappear(TY_QR, det_to=3))
        # self.add_layer(ExecutorTryPicClick(CW_FJAN,det_to=1))
        # self.add_layer(ExecutorTryClickPicDisappear(TY_QR,det_to=3))
        # self.add_layer(ExecutorTryPicClick(CW_FJAN,det_to=1))
        # self.add_layer(ExecutorTryClickPicDisappear(TY_QR,det_to=3))


if __name__ == '__main__':
    init_auto_core(1)
    DAGPetDecompEquipment().run(DNFCtx())

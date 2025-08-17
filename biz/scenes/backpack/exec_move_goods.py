from auto_easy import Ctx, ExecutorTryPicClick
from auto_easy.dag.dag import EmptyDAG, DAG
from auto_easy.dag.executor import Executor, ExecutorPicClick, ExecutorPicClickAndWaitDisappear
from auto_easy.dag.layer import LayerConf
from biz.det_pic import *
from biz.models.ctx_dnf import DNFCtx
from biz.scenes import DAGAny2Town
from biz.win_core import init_auto_core


# from biz.scenes.backpack.exec_backpack_origianize import DAGBackpackOrganize

class DAGStoreGoods(DAG):
    def __init__(self):
        super().__init__(name='一键存金库')

    def _init_layer(self, ctx: Ctx):
        self.add_layer(ExecutorPicClick(ZJM_BB))
        self.add_layer(ExecutorPicClick(BB_JK))
        self.add_layer(ExecutorPicClick(BB_MXTJK))
        self.add_layer(ExecutorPicClick(BB_ZDCF, bf_sleep=1))
        self.add_layer(ExecutorPicClickAndWaitDisappear(BB_WPYDQR, bf_sleep=1), conf=LayerConf(skip_err=True))


# def new_dag_open_mxtjk():
#     dag = EmptyDAG('打开冒险团金库')
#     dag.add_layer(ExecutorPicClick(ZJM_BB))
#     dag.add_layer(ExecutorPicClick(BB_JK))
#     dag.add_layer(ExecutorPicClick(BB_MXTJK))
#     return dag


# def new_dag_all_store():
#     dag = EmptyDAG('冒险团金库一件存',retry_mode=1)
#     dag.add_layer(ExecutorPicClick(BB_JK,bf_sleep=2))
#     dag.add_layer(ExecutorPicClick(BB_MXTJK))
#     dag.add_layer(ExecutorPicDet(BB_MXTJKYX,det_to=10))
#     dag.add_layer(ExecutorPicClick(BB_ZDCF,bf_sleep=1))
#     dag.add_layer(ExecutorPicClickAndWaitDisappear(BB_WPYDQR,bf_sleep=1), conf=LayerConf(skip_err=True))
#     return dag


class ExecutorMoveToBp(Executor):
    def __init__(self, pic_name):
        super().__init__('冒险团金库取物品')
        self.pic_name = pic_name

    def _exec_optional(self, ctx: DNFCtx):
        # TODO: 寻找是否存在物品
        ExecutorPicClick(ZJM_BB, det_to=3, af_sleep=1).run(ctx)
        ExecutorPicClick(BB_JK, det_to=3, af_sleep=1).run(ctx)
        ExecutorPicClick(BB_MXTJK, det_to=3, af_sleep=1).run(ctx)

        dag = EmptyDAG('冒险团金库取物品')
        dag.add_layer(ExecutorPicClick(BB_ZDPX))
        dag.add_layer(ExecutorPicClick(self.pic_name))
        dag.add_layer(ExecutorPicClick(BB_FJBB))
        # TODO: 控制数量
        dag.add_layer(ExecutorPicClick(BB_WPJY))
        dag.add_layer(ExecutorPicClick(BB_WPYDQR))
        return dag.run(ctx)

class DagMakeBZYJSMenPiao(DAG):
    def __init__(self):
        super().__init__(name='冒险团金库取物品')
    def _init_layer(self, ctx: Ctx):
        self.add_layer(ExecutorPicClick(ZJM_DZ))
        self.add_layer(ExecutorPicClick(ZJM_ZZ))
        self.add_layer(ExecutorPicClick(ZZ_QT))
        self.add_layer(ExecutorPicClick(ZZ_BZYJS))
        self.add_layer(ExecutorPicClick(ZZ_TH))
        for i in range(3):
            self.add_layer(ExecutorPicClick(ZZ_BZYJSSYP,det_to=3))
            self.add_layer(ExecutorPicClick(TY_JH,click_times=8))
            self.add_layer(ExecutorPicClick(ZZ_ZZ))
            self.add_layer(ExecutorPicClick(TY_QR,det_to=2))
            self.add_layer(ExecutorTryPicClick(TY_QR,det_to=2))
            self.add_layer(ExecutorTryPicClick(TY_QR,det_to=2))

class DagAutoMakeBZYJSMenPiao(DAG):
    def __init__(self):
        super().__init__(name='自动制作暴走深渊门票')

    def _init_layer(self, ctx: Ctx):
        self.add_layer(ExecutorMoveToBp(BB_JSLH))
        self.add_layer(DAGAny2Town())
        self.add_layer(DagMakeBZYJSMenPiao())
        self.add_layer(DAGAny2Town())
        self.add_layer(DAGStoreGoods())


if __name__ == '__main__':
    init_auto_core(2)
    # print(DAGStoreGoods().run(DNFCtx()))
    DagAutoMakeBZYJSMenPiao().run(DNFCtx())
    # DAGAny2Town().run(DNFCtx())
    # succ = DagMakeBZYJSMenPiao().run(DNFCtx())
    # DAGAny2Town().run(DNFCtx())
    # DAGStoreGoods().run(DNFCtx())
    # succ = DAGBackpackOrganize().run(DNFCtx())
    # succ = new_dag_all_store().run(Ctx())
    # print(succ)

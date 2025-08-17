import time

from auto_easy import logger, Ctx, ExecutorPicClickAndWaitDisappear, ExecutorTryPicClick
from auto_easy.dag.dag import DAG, SimpleDAG
from auto_easy.dag.executor import ExecutorPicClick, ExecutorPicDet, Executor
from auto_easy.dag.layer import DAGLayerSwitchOne, DAGLayerLoopSwitch
from biz.det_pic import BB_JRCS, BB_WFCS, BB_GBDK, BB_CS, BB_QR, ZZ_HDDJQR, BB_JRFJ, BB_WFFJ, BB_FJ, TY_FH, ZJM_BB, \
    BB_ZBXXYX, \
    BB_ZBXXWX, BB_CL, BB_ZB, BB_ZLP, BB_ZBXL, BB_XLAN
from biz.models.ctx_dnf import DNFCtx
from biz.win_core import biz_auto, init_auto_core


class DAGSaleEquipment(DAG):
    def __init__(self):
        super().__init__(name='装备出售')

    def _init_layer(self, ctx: DNFCtx):
        if not (
                ctx.backpack_info.sale_l1 or
                ctx.backpack_info.sale_l2 or
                ctx.backpack_info.sale_l3 or
                ctx.backpack_info.sale_l4 or
                ctx.backpack_info.sale_l5):
            return True
        self.add_layer(ExecutorPicClick(ZJM_BB))
        self.add_layer(ExecutorPicClick(BB_JRCS, bf_sleep=1))
        self.add_layer(ExecutorPicClick(BB_ZB, af_sleep=1))

        self.add_layer(ExecutorPicDet(BB_GBDK, det_to=5))  # 等待弹框
        self.add_layer(ExecutorZBOption(
            [
                ctx.backpack_info.sale_l1,
                ctx.backpack_info.sale_l2,
                ctx.backpack_info.sale_l3,
                ctx.backpack_info.sale_l4,
                ctx.backpack_info.sale_l5,
                ctx.backpack_info.sale_l6,
            ]
        ))

        layer_switch = DAGLayerSwitchOne(loop_to=3)
        layer_switch.add_branch(
            SimpleDAG('无物品售卖',
                      [
                          ExecutorPicDet(BB_WFCS),
                          ExecutorPicClickAndWaitDisappear(BB_GBDK)
                      ])
        )
        layer_switch.add_branch(
            SimpleDAG('售卖物品',
                      [
                          ExecutorPicClick(BB_CS, hit_err_print=False),
                          ExecutorPicClickAndWaitDisappear(BB_QR, af_sleep=3),
                          ExecutorPicClickAndWaitDisappear(ZZ_HDDJQR, det_to=5),
                          ExecutorPicClickAndWaitDisappear(BB_GBDK)
                      ])
        )
        self.add_layer(layer_switch)


class DAGSaleGoods(DAG):
    def __init__(self):
        super().__init__(name='材料出售')

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_BB))
        self.add_layer(ExecutorPicClick(BB_JRCS, bf_sleep=1))
        self.add_layer(ExecutorPicDet(BB_GBDK, det_to=5))  # 等待弹框
        # self.add_layer(ExecutorTryPicClick(BB_ZLP, af_sleep=1))
        self.add_layer(ExecutorPicClick(BB_CL, af_sleep=1))

        self.add_layer(ExecutorZBOption(
            [True, False, False, False, False, False, False]
        ))
        self.add_layer(ExecutorTryPicClick(BB_CS))
        self.add_layer(ExecutorTryPicClick(BB_QR))


class ExecutorZBOption(Executor):
    def __init__(self, options: list[bool]):
        super().__init__('装备选项')
        self.options = options

    def _exec_optional(self, ctx: Ctx) -> bool:
        time.sleep(1)

        def def_f():
            pics = [BB_ZBXXYX, BB_ZBXXWX]
            det = biz_auto().loop_find_pics(pics, to=1)
            boxes = det.get_boxes(sort_mode=1, dis_err=20)
            return boxes

        boxes = def_f()
        if len(boxes) != len(self.options):
            time.sleep(3)
            boxes = def_f()

        if len(boxes) != len(self.options):
            logger.error('识别框数（{}）与选项数不匹配（{}）'.format(len(boxes), len(self.options)))
            # 这里默认成功
            return True

        for i, opt in enumerate(self.options):
            box = boxes[i]
            cur_choice = box.parent_name == BB_ZBXXYX
            if opt == cur_choice:
                continue
            logger.info('点击装备选项({}-{})： {}'.format(i + 1, opt, box))
            biz_auto().left_click_in_box(box, af_sleep=0.5)

        return True


class DAGDecompEquipment(DAG):
    def __init__(self):
        super().__init__(name='装备分解')

    def _init_layer(self, ctx: DNFCtx = None):
        if not (
                ctx.backpack_info.decomp_l1 or
                ctx.backpack_info.decomp_l2 or
                ctx.backpack_info.decomp_l3 or
                ctx.backpack_info.decomp_l4 or
                ctx.backpack_info.decomp_l5):
            return True

        self.add_layer(ExecutorPicClick(ZJM_BB))
        self.add_layer(ExecutorPicClick(BB_JRFJ, bf_sleep=0.5))
        self.add_layer(ExecutorPicDet(BB_GBDK, det_to=5))  # 等待弹框
        self.add_layer(ExecutorZBOption(
            [
                ctx.backpack_info.decomp_l1,
                ctx.backpack_info.decomp_l2,
                ctx.backpack_info.decomp_l3,
                ctx.backpack_info.decomp_l4,
                ctx.backpack_info.decomp_l5,
                ctx.backpack_info.decomp_l6,
            ]
        ))

        layer_switch = DAGLayerSwitchOne(loop_to=3)
        layer_switch.add_branch(
            SimpleDAG('无装备分解',
                      [
                          ExecutorPicDet(BB_WFFJ),
                          ExecutorPicClickAndWaitDisappear(BB_GBDK)
                      ])
        )
        layer_switch.add_branch(
            SimpleDAG('进行装备分解',
                      [
                          ExecutorPicClick(BB_FJ, hit_err_print=False),
                          ExecutorPicClickAndWaitDisappear(BB_QR, af_sleep=3),
                          ExecutorPicClickAndWaitDisappear(ZZ_HDDJQR, det_to=5),
                          ExecutorPicClickAndWaitDisappear(BB_GBDK)
                      ])
        )
        self.add_layer(layer_switch)


class DAGQuitBackpack(DAG):
    def __init__(self):
        super().__init__('主动退出背包')

    def _init_layer(self, ctx: DNFCtx = None):
        layer1 = DAGLayerLoopSwitch(loop_to=10, loop_sleep=1)
        layer1.add_branch(ExecutorPicClick(BB_GBDK, det_to=0))
        layer1.add_branch(ExecutorPicClick(TY_FH, det_to=0), is_finish=True)
        self.add_layer(layer1)

class DAGXiuliZB(DAG):
    def __init__(self):
        super().__init__(name='修理装备')

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_BB))
        self.add_layer(ExecutorPicClick(BB_ZBXL, det_to=5))
        self.add_layer(ExecutorPicClick(BB_XLAN, det_to=1))  # 等待弹框

if __name__ == '__main__':
    init_auto_core(3)
    ctx = DNFCtx()
    print(DAGXiuliZB().run(ctx))


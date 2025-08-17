from auto_easy import Ctx, ExecutorPicClickAndWaitDisappear
from auto_easy.dag.dag import DAG
from auto_easy.dag.executor import ExecutorPicClick, ExecutorPicDet
from auto_easy.dag.layer import DAGLayerLoopSwitch
from biz.det_pic import *
from biz.models.ctx_dnf import DNFCtx
from biz.scenes.route.exec_dxc_2_any import DAGDXC2Town, ExecDXC2Town, ExecutorDead2Town
from biz.win_core import init_auto_core


class DAGAny2Town(DAG):
    def __init__(self):
        super().__init__('任意页面返回到城镇')

    def _init_layer(self, ctx: Ctx):
        switch_layer = DAGLayerLoopSwitch(loop_to=60, loop_sleep=1, ignore_branch_err=True)

        # 游戏休息中或者登录页面
        switch_layer.add_branch(ExecutorPicClick(ZJM_HDGBSDMS, det_to=0, click_area_rate=(0.95, 1, 1, 1)))
        switch_layer.add_branch(ExecutorPicClick(ZJM_KSYX, det_to=0))
        switch_layer.add_branch(ExecutorPicClick(XZJS_KSYX, det_to=0))

        # 日常活动返回到主城镇
        switch_layer.add_branch(ExecutorPicClick(ZJM_LQ, det_to=0))
        switch_layer.add_branch(ExecutorPicClickAndWaitDisappear(ZJM_HDGBAN, det_to=0))
        switch_layer.add_branch(ExecutorPicClick(TY_ZDJJ, det_to=0))

        # 道具背包页面返回
        switch_layer.add_branch(ExecutorPicClick(TY_LJSY, det_to=0))
        switch_layer.add_branch(ExecutorPicClick(TY_CH, det_to=0))
        switch_layer.add_branch(ExecutorPicClick(TY_FH, det_to=0))
        switch_layer.add_branch(ExecutorPicClick(TY_QR, det_to=0))
        switch_layer.add_branch(ExecutorPicClick(ZJM_QX, det_to=0))




        # 过去的任务（完成弹框中过去的任务）
        switch_layer.add_branch(ExecutorPicClick(RW_DCWCGQDRW, det_to=0))
        switch_layer.add_branch(ExecutorPicClick(RW_ZDWC, det_to=0))

        # 地下城返回到城镇
        switch_layer.add_branch(ExecutorDead2Town())  # 死亡后返回城镇
        switch_layer.add_branch(ExecDXC2Town())  # 选择地下城页面地图弹框
        switch_layer.add_branch(DAGDXC2Town())  # 地下城主动返回城镇
        switch_layer.add_branch(ExecutorPicDet(ZJM_YX, det_to=0), is_finish=True)

        # 重生之我在地下城
        switch_layer.add_branch(ExecutorPicClick(HD_CSJNXZ, det_to=0))
        switch_layer.add_branch(ExecutorPicClick(HD_CSJSYX, det_to=0))
        switch_layer.add_branch(ExecutorPicClick(HD_CSFHCZ, det_to=0))

        self.add_layer(switch_layer)
        self.add_layer(switch_layer)


if __name__ == '__main__':
    init_auto_core(1)
    print(DAGAny2Town().run(DNFCtx()))

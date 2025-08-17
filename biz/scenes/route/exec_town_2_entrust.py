from auto_easy import ExecutorTryPicClick, ExecutorPicDet
from auto_easy.dag.dag import DAG
from auto_easy.dag.executor import ExecutorPicClick
from auto_easy.dag.layer import LayerConf
from biz.det_pic import *
from biz.models.ctx_dnf import DNFCtx
from biz.win_core import init_auto_core


class EntrustRouteConf:
    def __init__(self, type_name, map_name, choose_times=0):
        self.type_pic = type_name
        self.map_pic = map_name
        self.choose_times = choose_times


class DAGExecEntrustRoute(DAG):
    def __init__(self, conf: EntrustRouteConf):
        self.conf = conf
        super().__init__('通过委托进入-{}'.format(self.conf.map_pic))

    def _init_layer(self, ctx: DNFCtx):
        ctx.dxc_info.world_map_l1 = '委托'
        ctx.dxc_info.world_map_l2 = '委托'
        ctx.dxc_info.world_map_l3 = '委托'
        ctx.dxc_info.dxc_map = self.conf.type_pic
        ctx.dxc_info.dxc_sub_map = self.conf.map_pic

        self.add_layer(ExecutorPicClick(ZJM_WT))
        self.add_layer(ExecutorPicDet(WT_TS, det_to=30))  # 等待委托页面渲染出来
        self.add_layer(ExecutorPicClick(self.conf.type_pic, det_to=5))
        self.add_layer(ExecutorPicClick(self.conf.map_pic, det_to=5))
        self.add_layer(ExecutorPicClick(WT_QWKRCDQ, af_sleep=5), LayerConf(skip_err=True))
        self.add_layer(ExecutorPicDet(TY_FH, det_to=30))

        if self.conf.choose_times == 999:
            self.add_layer(ExecutorTryPicClick(TY_JSQ, det_to=3))
            self.add_layer(ExecutorTryPicClick(BB_AJZD, det_to=3))
            self.add_layer(ExecutorTryPicClick(BB_AJSR, det_to=3))

        self.add_layer(ExecutorPicClick(WT_RCAN, det_to=3))
        self.add_layer(ExecutorTryPicClick(TY_QR, det_to=2))
        return True


class DAGExecEntrustXDTX(DAG):
    def __init__(self):
        # self.conf = conf
        super().__init__('通过委托进入小队突袭')

    def _init_layer(self, ctx: DNFCtx):
        ctx.dxc_info.world_map_l1 = '委托'
        ctx.dxc_info.world_map_l2 = '委托'
        ctx.dxc_info.world_map_l3 = '委托'
        ctx.dxc_info.dxc_map = WT_RCAN
        ctx.dxc_info.dxc_sub_map = WT_XDTX

        self.add_layer(ExecutorPicClick(ZJM_WT))
        self.add_layer(ExecutorPicClick(WT_XDTX))
        self.add_layer(ExecutorPicClick(XDTX_YZDBD))
        self.add_layer(ExecutorPicClick(XDTX_ZDBD, det_to=5))
        self.add_layer(ExecutorPicClick(XDTX_BDWC, det_to=5))
        self.add_layer(ExecutorPicClick(TY_QR, det_to=5))
        self.add_layer(ExecutorPicClick(XDTX_RC, det_to=3))
        self.add_layer(ExecutorPicClick(TY_QR, det_to=5))
        # self.add_layer(ExecutorPicClick(WT_QWKRCDQ, af_sleep=3), LayerConf(skip_err=True))
        # self.add_layer(ExecutorPicDet(TY_FH, det_to=15))

        # self.add_layer(ExecutorPicNotExists(ST_RCCLBZ, det_to=1))
        # self.add_layer(ExecutorTryPicClick(TY_QR, det_to=2))
        return True


# exec_enter_nshy = ExecEntrustRoute('纳斯哈伊', WT_TS, WT_NSHY)
exec_enter_wxjt = DAGExecEntrustRoute(EntrustRouteConf(WT_TS, WT_YSJT))
exec_enter_nypl = DAGExecEntrustRoute(EntrustRouteConf(WT_ZCDXC, WT_NYPL))
exec_enter_xbsy = DAGExecEntrustRoute(EntrustRouteConf(WT_TS, WT_XBSY, choose_times=999))
if __name__ == '__main__':
    init_auto_core(2)
    # succ = DAGExecEntrustXDTX().run(DNFCtx())
    succ = DAGExecEntrustRoute(EntrustRouteConf(WT_RCDXC,WT_SYBZYJS)).run(DNFCtx())
    print(succ)

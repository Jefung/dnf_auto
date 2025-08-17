from auto_easy import Direction, set_env, DepInfo
from auto_easy.dag.dag import SimpleDAG
from auto_easy.dag.executor import Executor, ExecutorPicClick, ExecutorPicDet
from auto_easy.dag.layer import DAGLayerLoopSwitch
from auto_easy.models.ctx import Ctx
from biz.click import order_click_pic
from biz.det_pic import *
from biz.det_pic import DT_FHAN, ZJM_XJAN
from biz.models.ctx_dnf import DNFCtx
from biz.scenes import ExecutorMove, ExecutorDep
from biz.win_core import biz_auto


class ExecEnterMap(Executor):
    def __init__(self):
        super().__init__("打开世界地图")

    def _hit_optional(self, ctx: Ctx) -> bool:
        pic_names = [ZJM_XJAN, ZJM_SZAN]
        ok = biz_auto().loop_find_pics(pic_names).is_detected
        return ok

        # 点击世界地图，在设置按钮的上方
        mdet = biz_auto().loop_find_pics(ZJM_SZAN)
        box = mdet.box.copy(-30, -30)
        # logger.debug('box: {}'.format(box))
        biz_auto().left_click_in_box(box=box, bf_sleep=0.3, af_sleep=0.2)
        return biz_auto().loop_find_pics(DT_FHAN).is_detected


class ExecMapRoute(Executor):
    def __init__(self, l1_pic, l2_pic, l3_pic,l4_pic, od_dir='', od_d: Direction = Direction.RIGHT, od_dis=400):
        super().__init__("世界地图内路由")
        self.l1_pic = l1_pic
        self.l2_pic = l2_pic
        self.l3_pic = l3_pic
        self.l4_pic = l4_pic
        self.outdoor_pic = od_dir
        self.outdoor_dir = od_d
        self.outdoor_dis = od_dis

    def _hit_optional(self, ctx: Ctx) -> bool:
        return True

    def _exec_optional(self, ctx: Ctx) -> bool:
        layer_switch_loop = DAGLayerLoopSwitch(loop_to=90, loop_sleep=1)

        # 分支1: 门外直接进
        if self.outdoor_pic:
            layer_switch_loop.add_branch(
                SimpleDAG(
                    '门外直接进',
                    [
                        ExecutorPicDet(self.outdoor_pic, det_to=0),
                        ExecutorMove(self.outdoor_dir, dis=self.outdoor_dis),
                        ExecutorPicDet(XZDXC_XZDXC, det_to=5),
                    ]),
                is_finish=True,
            )


        layer_switch_loop.add_branch(
            SimpleDAG('点击l4',
                      [
                          ExecutorPicClick(self.l4_pic, det_to=0),
                          ExecutorPicDet(XZDXC_XZDXC, det_to=120),  # 地图上可能要走很远
                      ]
                      ),
            is_finish=True,
        )
        layer_switch_loop.add_branch(
            SimpleDAG('点击l3', [ExecutorPicClick(self.l3_pic, det_to=0)])
        )
        layer_switch_loop.add_branch(
            SimpleDAG('点击l2', [ExecutorPicClick(self.l2_pic, det_to=0)])
        )
        layer_switch_loop.add_branch(
            SimpleDAG('点击l1', [ExecutorPicClick(self.l1_pic, det_to=0)]),
        )
        layer_switch_loop.add_branch(
            SimpleDAG('回到首页', [ExecutorPicClick(DT_EJSJDTLP, det_to=0)])
        )
        layer_switch_loop.add_branch(
            SimpleDAG('进入地图', [
                ExecutorPicClick(ZJM_SZAN, det_to=0, x_offset=-30, y_offset=-30, af_sleep=1),
            ]),
        )
        ok = layer_switch_loop.run(ctx)
        if not ok:
            return False

        mdet = biz_auto().loop_find_pics(XZDXC_XZDXC, to=120)
        return mdet.is_detected


class ExecExitMap(ExecutorDep):
    def __init__(self):
        super().__init__("退出世界地图")

    @property
    def dep_info(self):
        return DepInfo(
            pic_includes=[DT_FHAN]
        )

    def _exec_optional(self, ctx: DNFCtx) -> bool:
        ok = order_click_pic([
            DT_FHAN,
        ])
        if not ok:
            return False

        # 待城镇出现
        mdet = biz_auto().loop_find_pics(ZJM_XJAN)
        return mdet.is_detected


if __name__ == '__main__':
    set_env('window_prefix', 'Phone-VB')

    ctx = Ctx()
    ans = ExecMapRoute(
        DT_YJZCALDDL,
        DT_YJBZBEMEGGBB,
        DT_EJBZLL,
        ZJM_LLMK,
        od_d=Direction.RIGHT,
        od_dis=400,
    ).run(Ctx())
    print(ans)
    # dag = SimpleDAG(
    #     '门外直接进',
    #     [
    #         ExecutorPicDet(ZJM_LLMK, det_to=0),
    #         ExecutorMove(Direction.RIGHT, dis=400),
    #         ExecutorPicDet(XZDXC_XZDXC, det_to=5),
    #     ])
    # print(dag.run(DNFCtx()))
    # ans = ExecMapRoute(DT_YJZCTJ, DT_YJBZHD, DT_EJBZHSLC).run(Ctx())
    # print(ans)

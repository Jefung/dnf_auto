from enum import Enum

from auto_easy import LayerConf, ExecutorPicDetAndMouseMove
from auto_easy.dag.dag import EmptyDAG
from auto_easy.dag.executor import Executor, ExecutorPicClick, ExecutorTryPicClick, ExecutorPicDet, \
    ExecutorPicTFSwitch
from auto_easy.models.ctx import Ctx
from biz.det_pic import *
from biz.det_pic import XZDXC_XZDXC
from biz.models.ctx_dnf import DNFCtx
from biz.scenes import ExecutorMove
from biz.win_core import biz_auto, init_auto_core


class DXCLevel(Enum):
    Level1 = ("普通", XZDXC_NDPT, XZDXC_NDPTYX)
    Level2 = ("冒险", XZDXC_NDMX, XZDXC_NDMXYX)
    Level3 = ("勇士", XZDXC_NDYS, XZDXC_NDYSYX)

    # Level3 = "勇士"
    def __init__(self, name, choose_pic, chosen_pic):
        self._name = name
        self._choose_pic = choose_pic
        self._chosen_pic = chosen_pic

    @property
    def name(self):
        return self._name

    @property
    def choose_pic(self):
        return self._choose_pic

    @property
    def chosen_pic(self):
        return self._chosen_pic


class ExecDXCRoute(Executor):
    def __init__(self, dxc_level: DXCLevel, pic_monster_map, pic_monster_sub_map, pic_mouse_move=None):
        super().__init__("选择地下城")
        self.dxc_level = dxc_level
        self.pic_monster_map = pic_monster_map
        self.pic_monster_sub_map = pic_monster_sub_map
        self.pic_mouse_move = pic_mouse_move

    def _hit_optional(self, ctx: Ctx) -> bool:
        return biz_auto().loop_find_pics(XZDXC_XZDXC).is_detected

    def _exec_optional(self, ctx: DNFCtx) -> bool:
        dag = EmptyDAG('选择地下城', retry_mode=1)
        dag.add_layer(
            ExecutorTryPicClick(TY_CH)
        )
        dag.add_layer(
            ExecutorPicTFSwitch(self.dxc_level.chosen_pic, self.dxc_level.choose_pic, True)
        )
        dag.add_layer(
            ExecutorPicClick(self.pic_monster_map, bf_sleep=1)
        )

        if self.pic_mouse_move:
            dag.add_layer(
                ExecutorPicDetAndMouseMove(self.pic_mouse_move,50,af_sleep=3),
                conf=LayerConf(skip_err=True),
            )

        dag.add_layer(
            ExecutorPicClick(self.pic_monster_sub_map, bf_sleep=1)
        )
        # 燃烧疲劳开关
        dag.add_layer(
            ExecutorPicTFSwitch(XZDXC_PLZRSK, XZDXC_PLZRSG, ctx.dxc_info.pl_rs, click_area_rate=(0.8, 0, 1, 1)),
            conf = LayerConf(skip_err=True)
        )
        # 可交易开关
        dag.add_layer(
            ExecutorPicTFSwitch(XZDXC_HDKJYK, XZDXC_HDKJYG, ctx.dxc_info.jy, click_area_rate=(0.8, 0, 1, 1)),
            conf = LayerConf(skip_err=True)

        )
        # 点击战斗开始
        dag.add_layer(
            ExecutorPicClick(XZDXC_ZDKS)
        )
        # (可选)提示弹框'确认是否获得不可交易'
        dag.add_layer(
            ExecutorTryPicClick(XZDXC_BZTS)
        )
        dag.add_layer(
            ExecutorTryPicClick(XZDXC_TSQR)
        )
        dag.add_layer(
            ExecutorPicDet(ST_STZSZAN, det_to=60)
        )
        return dag.run(ctx)


if __name__ == '__main__':
    # set_env('window_prefix', 'Phone-9a')
    init_auto_core(3)
    ctx = DNFCtx()
    ctx.dxc_info.jy = False
    # ExecEnterMap().run(Ctx())
    # ExecMapRoute(DT_YJZCALDDL, DT_YJBZBEMEGGBB, DT_EJBZLL).run(Ctx())
    ExecutorPicTFSwitch(XZDXC_HDKJYK, XZDXC_HDKJYG, ctx.dxc_info.jy, click_area_rate=(0.8, 0, 1, 1)).run(ctx)

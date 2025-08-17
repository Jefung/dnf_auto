import datetime

from auto_easy import DAG, ExecutorPicClick, Ctx, ExecutorPicTFSwitch, ExecutorTryPicClick, \
    ExecutorTryClickPicDisappear, ExecutorPicDetAndMouseMove, ExecutorPicClickAndWaitDisappear
from biz.det_pic import GH_QD, GH_QDYX, GH_BX80M, GH_PTQD, TY_QR, GH_JZ, GH_JZYX, GH_JZAN, ZJM_GH, GH_JZSZ, GH_JZLZ, \
    GH_GHSD, GH_GHSD2J, GH_GHSTJSP, GH_GHSLYT, GH_GHSSLZD, TY_GM, GH_SY, GH_MHMG5, GH_FSKZ, GH_MG, TY_CH
from biz.models.ctx_dnf import DNFCtx
from biz.win_core import init_auto_core


class SubDAGQiandao(DAG):
    def __init__(self):
        super().__init__('工会签到')

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicTFSwitch(GH_QDYX, GH_QD, True))
        self.add_layer(ExecutorTryPicClick(GH_BX80M, bf_sleep=3))
        self.add_layer(ExecutorTryPicClick(GH_PTQD, bf_sleep=3))
        self.add_layer(ExecutorTryClickPicDisappear(TY_QR, det_to=5))


class SubDAGJuanzeng(DAG):
    def __init__(self):
        super().__init__('工会捐赠')

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicTFSwitch(GH_JZYX, GH_JZ, True))
        self.add_layer(ExecutorTryPicClick(GH_JZAN, bf_sleep=3))
        self.add_layer(ExecutorTryPicClick(TY_QR))


class SubDAGGetAward(DAG):
    def __init__(self):
        super().__init__('工会捐赠奖励获取')

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicTFSwitch(GH_JZYX, GH_JZ, True))
        self.add_layer(ExecutorTryPicClick(GH_JZSZ, det_to=3))
        self.add_layer(ExecutorTryPicClick(TY_QR, det_to=3))
        self.add_layer(ExecutorTryPicClick(GH_JZLZ, det_to=3))
        self.add_layer(ExecutorTryPicClick(TY_QR, det_to=3))


class DAGGonghuiTask(DAG):

    def __init__(self, hit_to=1.0):
        self.hit_to = hit_to
        super().__init__('工会每日任务', retry_mode=0)

    #
    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_GH, af_sleep=2))
        self.add_layer(SubDAGQiandao())
        self.add_layer(SubDAGJuanzeng())
        self.add_layer(SubDAGGetAward())
        # self.add_layer(ExecutorPicClickAndWaitDisappear(TY_FH))


class DAGGonghuiBuyLYT(DAG):

    def __init__(self, hit_to=1.0):
        self.hit_to = hit_to
        super().__init__('工会购买炉岩碳', retry_mode=0)

    #
    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_GH, af_sleep=2))
        self.add_layer(ExecutorPicClick(GH_GHSD, det_to=5))
        self.add_layer(ExecutorPicClick(GH_GHSD2J, det_to=5))
        self.add_layer(ExecutorPicDetAndMouseMove(GH_GHSTJSP, distance=100, af_sleep=3))
        self.add_layer(ExecutorPicClick(GH_GHSLYT, det_to=5))
        self.add_layer(ExecutorPicClick(GH_GHSSLZD, det_to=5))
        self.add_layer(ExecutorPicClick(TY_GM, det_to=5))
        self.add_layer(ExecutorPicClickAndWaitDisappear(TY_QR, det_to=5))


class DAGGonghuiMigong(DAG):

    def __init__(self):
        super().__init__('工会梦幻迷宫（周一周三）', retry_mode=0)

    #
    def _init_layer(self, ctx: DNFCtx):
        today = datetime.datetime.today().weekday()
        if today not in [0, 2]:
            self.add_layer(ExecutorPicClick(ZJM_GH))
            return
        self.add_layer(ExecutorPicClick(ZJM_GH, af_sleep=2))
        self.add_layer(ExecutorPicClick(GH_SY))
        self.add_layer(ExecutorPicClick(GH_MG))
        self.add_layer(ExecutorTryPicClick(TY_CH))
        self.add_layer(ExecutorPicClick(GH_MHMG5))
        self.add_layer(ExecutorPicClick(GH_FSKZ))
        self.add_layer(ExecutorPicClick(TY_QR))


if __name__ == '__main__':
    init_auto_core(1)

    print(DAGGonghuiMigong().run(Ctx()))

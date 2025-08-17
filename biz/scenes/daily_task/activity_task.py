from auto_easy import DAG, ExecutorPicClick, ExecutorTryPicClick, ExecutorPicDetAndMouseMove, DAGLayerLoopSwitch, \
    ExecutorTryPicMultiClick
from biz.det_pic import *
from biz.models.ctx_dnf import DNFCtx
from biz.win_core import init_auto_core


class DAGDailyQiandao(DAG):
    def __init__(self, hit_to=1.0):
        self.hit_to = hit_to
        super().__init__('每日签到', retry_mode=0)

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_HD))
        self.add_layer(ExecutorTryPicClick(HD_XDHD))
        self.add_layer(ExecutorTryPicClick(HD_YJQD))
        self.add_layer(ExecutorTryPicClick(TY_LJSY))
        self.add_layer(ExecutorTryPicClick(TY_QR))


class DAGDailyKuangdong(DAG):
    def __init__(self, hit_to=1.0):
        self.hit_to = hit_to
        super().__init__('神秘矿洞活动', retry_mode=0)

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_HD))
        self.add_layer(ExecutorPicClick(HD_GSQT))
        self.add_layer(ExecutorTryPicClick(HD_SMKD))
        self.add_layer(ExecutorTryPicClick(HD_TSZL))
        self.add_layer(ExecutorTryPicClick(HD_LQ))
        self.add_layer(ExecutorTryPicClick(HD_LQ, bf_sleep=2))
        self.add_layer(ExecutorTryPicClick(HD_LQ, bf_sleep=2))

        self.add_layer(ExecutorTryPicClick(HD_SMKDGBAN, bf_sleep=1))
        self.add_layer(ExecutorPicClick(HD_DQSC, bf_sleep=1, y_offset=30))
        self.add_layer(ExecutorTryPicClick(TY_QR))


class DAGDailyJiabaili(DAG):
    def __init__(self, hit_to=1.0):
        self.hit_to = hit_to
        super().__init__('每日领取加百利门票', retry_mode=0)

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_HD))
        self.add_layer(ExecutorPicClick(HD_XDHD))
        self.add_layer(ExecutorPicDetAndMouseMove(HD_QDHD, 100, af_sleep=5))
        self.add_layer(ExecutorTryPicClick(HD_JBLHD))
        self.add_layer(ExecutorTryPicClick(HD_JBLHDLQ))


class DAGDailyJixiegongfang(DAG):
    def __init__(self):
        super().__init__('机械工坊制作', retry_mode=0)

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_HD))
        self.add_layer(ExecutorPicClick(HD_XDHD))
        self.add_layer(ExecutorPicClick(HD_JXGF))
        self.add_layer(ExecutorPicClick(HD_JXGFZZSL, det_to=3))
        self.add_layer(ExecutorPicClick(BB_AJZD, det_to=3))
        self.add_layer(ExecutorPicClick(BB_AJSR))
        self.add_layer(ExecutorPicClick(HD_JXGFZZAN, det_to=3))
        self.add_layer(ExecutorPicClick(TY_LJSY, det_to=5))


class DAGDailyBangBenDaoJiShi(DAG):
    def __init__(self):
        super().__init__('版本倒计时', retry_mode=0)

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_HD))
        # self.add_layer(ExecutorPicClick(HD_HD))
        self.add_layer(ExecutorPicClick(HD_XBBDJS))
        self.add_layer(ExecutorTryPicClick(HD_QD))
        self.add_layer(ExecutorTryPicClick(TY_QR, det_to=3))
        self.add_layer(ExecutorTryPicClick(HD_200BQ, det_to=3))


class DAGDailyHuoYue(DAG):
    def __init__(self):
        super().__init__('每日活跃', retry_mode=0)

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_HD))
        self.add_layer(ExecutorPicClick(HD_HD))
        self.add_layer(ExecutorPicClick(HD_MRHY))
        self.add_layer(ExecutorTryPicClick(HD_LQ))
        # self.add_layer(ExecutorTryPicClick(TY_QR,det_to=3))
        # self.add_layer(ExecutorTryPicClick(HD_200BQ,det_to=3))


class DAGDailyHunDunMXJ(DAG):
    def __init__(self):
        # self.hit_to = hit_to
        super().__init__('同战混沌冒险记', retry_mode=0)

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_HD))
        self.add_layer(ExecutorPicClick(RW_HQBS))
        self.add_layer(ExecutorTryPicClick(HD_LJLQ))
        self.add_layer(ExecutorTryPicClick(TY_QR))
        self.add_layer(ExecutorTryPicClick(HD_LJLQ))
        self.add_layer(ExecutorTryPicClick(TY_QR))
        self.add_layer(ExecutorTryPicClick(HD_LJLQ))
        self.add_layer(ExecutorTryPicClick(TY_QR))
        self.add_layer(ExecutorTryPicClick(TY_CH))

        layer = DAGLayerLoopSwitch(loop_to=30, loop_sleep=1, ignore_branch_err=True)
        layer.add_branch(ExecutorPicClick(HD_YG, det_to=0))
        layer.add_branch(ExecutorPicClick(TY_QR, det_to=0))
        layer.add_branch(ExecutorPicClick(TY_CH, det_to=0))
        layer.add_branch(ExecutorPicClick(HD_YDBS, det_to=0))
        self.add_layer(layer)
        # self.add_layer(ExecutorTryPicClick(HD_YDBS))
        # self.add_layer(ExecutorTryPicClick(HD_YG,af_sleep=5))
        # self.add_layer(ExecutorTryPicClick(TY_QR))
        # self.add_layer(ExecutorTryPicClick(TY_CH))
        # self.add_layer(ExecutorTryPicClick(HD_YG,af_sleep=5))
        # self.add_layer(ExecutorTryPicClick(TY_QR))
        # self.add_layer(ExecutorTryPicClick(TY_CH))
        # self.add_layer(ExecutorTryPicClick(HD_YG,af_sleep=5))
        # self.add_layer(ExecutorTryPicClick(TY_QR))
        # self.add_layer(ExecutorTryPicClick(TY_CH))


class DAGGetPL10(DAG):
    def __init__(self):
        # self.hit_to = hit_to
        super().__init__('领取疲劳福利', retry_mode=0)

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_FL))
        self.add_layer(ExecutorPicClick(ZJM_CJNLZ))

        # layer = LayerLopp
        switch_layer = DAGLayerLoopSwitch(loop_to=10, loop_sleep=1, ignore_branch_err=True)
        switch_layer.add_branch(ExecutorTryPicClick(FL_LQPLZ, det_to=0, af_sleep=1))
        switch_layer.add_branch(ExecutorTryPicClick(FL_1000TL, det_to=0, af_sleep=1))
        switch_layer.add_branch(ExecutorTryPicClick(TY_QR, det_to=0, af_sleep=1))

        self.add_layer(switch_layer)


class DAGDailySailiyaXinyi(DAG):
    def __init__(self):
        super().__init__('领取赛利亚心意', retry_mode=0)

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_HD))
        self.add_layer(ExecutorPicClick(HD_HD))
        self.add_layer(ExecutorPicClick(HD_SLYXY))
        self.add_layer(ExecutorPicClick(HD_KJS))


class DAGDailyHengJi(DAG):
    def __init__(self):
        super().__init__('原始痕迹日日送', retry_mode=0)

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_HD))
        self.add_layer(ExecutorPicClick(HD_HD))
        self.add_layer(ExecutorPicClick(HD_YSHJRRS))
        self.add_layer(ExecutorPicClick(HD_LQ))


class DAGDailyZhuijizhe(DAG):
    def __init__(self):
        super().__init__('失控的追击者', retry_mode=0)

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_HD))
        self.add_layer(ExecutorPicClick(ZJM_HD))
        self.add_layer(ExecutorPicClick(HD_SKDZJZ))
        self.add_layer(ExecutorTryPicMultiClick(HD_LQ, click_sleep=3))


if __name__ == '__main__':
    init_auto_core(1)
    # print(DAGGetPL10().run(DNFCtx()))
    print(DAGDailyBangBenDaoJiShi().run(DNFCtx()))
    # ExecutorPicDetAndMouseMove(HD_QDHD,200).run(DNFCtx())

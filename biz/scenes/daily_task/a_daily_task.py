from auto_easy import DAG, ExecutorPicClick, ExecutorPicTFSwitch, ExecutorTryPicClick, \
    ExecutorTryClickPicDisappear, LayerConf, ExecutorTryPicMultiClick
from biz.det_pic import *
from biz.models.ctx_dnf import DNFCtx
from biz.scenes import DAGAny2Town
from biz.scenes.backpack.exec_backpack_origianize import DAGSaleEquipment, DAGDecompEquipment, DAGSaleGoods, DAGXiuliZB
from biz.scenes.backpack.exec_move_goods import DAGStoreGoods
from biz.scenes.backpack.exec_pet import DAGPetDecompEquipment
from biz.scenes.daily_task.activity_task import DAGDailyQiandao, DAGDailyBangBenDaoJiShi, DAGDailyHuoYue, \
    DAGDailyHunDunMXJ, \
    DAGDailySailiyaXinyi, \
    DAGDailyHengJi, DAGDailyZhuijizhe, DAGGetPL10
from biz.scenes.daily_task.buy_task import DAGBuyTaila, DAGBuyStar, DAGBuyFuhuobi, DAGBuyWuse, DAGBuyJDC
from biz.scenes.daily_task.gonghui_task import DAGGonghuiTask, DAGGonghuiMigong
from biz.scenes.daily_task.mail_task import DAGGetMXTMail, DAGGetJueSeMail
from biz.scenes.daily_task.merge_task import SubDAGKPMerge, SubDAGHuizhangMerge
from biz.scenes.daily_task.richeng_task import DAGRichengTask, DAGSutongGBL
from biz.win_core import init_auto_core


class DAGGetAwardTask(DAG):
    def __init__(self):
        super().__init__('每日奖励领取', retry_mode=0)

    #
    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_MX, af_sleep=2))
        self.add_layer(ExecutorPicClick(ZJM_MR, af_sleep=2))
        self.add_layer(ExecutorPicTFSwitch(CJ_MRCJYX, CJ_MRCJWX, True))
        self.add_layer(ExecutorTryPicClick(CJ_YJLQ))
        self.add_layer(ExecutorTryClickPicDisappear(TY_QR, det_to=5))


class DAGGetZhanLingTask(DAG):
    def __init__(self):
        super().__init__('战令任务完成', retry_mode=0)

    #
    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_ZL, af_sleep=2))
        self.add_layer(ExecutorPicClick(ZL_RW, af_sleep=2))
        self.add_layer(ExecutorPicClick(ZL_YJLQ))


class DAGShengMiShangDianBug(DAG):
    def __init__(self):
        super().__init__('神秘商店购买')

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_SMSD, af_sleep=5))

        if ctx.shenmishangdian_buy.yinzhang:
            self.add_layer(ExecutorTryPicMultiClick(WP_YZ))
        if ctx.shenmishangdian_buy.tiaozhengxiang:
            self.add_layer(ExecutorTryPicMultiClick(WP_TZX))
        if ctx.shenmishangdian_buy.luyantang:
            self.add_layer(ExecutorTryPicMultiClick(WP_LYT))
        if ctx.shenmishangdian_buy.zhangyuwanzi:
            self.add_layer(ExecutorTryPicMultiClick(WP_ZYWZ))
        if ctx.shenmishangdian_buy.jinsexiaojingti:
            self.add_layer(ExecutorTryPicMultiClick(WP_JSXJT))
        if ctx.shenmishangdian_buy.huizhang:
            self.add_layer(ExecutorTryPicMultiClick(WP_HZGZ))

        if ctx.shenmishangdian_buy.shuqianghuizhang:
            self.add_layer(ExecutorTryPicMultiClick(WP_SQHZ))
        if ctx.shenmishangdian_buy.chongwubinggan:
            self.add_layer(ExecutorTryPicMultiClick(WP_CWBG))
        self.add_layer(ExecutorTryPicClick(TY_GM, af_sleep=1))
        self.add_layer(ExecutorTryPicClick(TY_GM))


common_task = [
    DAGSaleEquipment(),
    DAGDecompEquipment(),
    DAGPetDecompEquipment(),

    DAGSaleGoods(),
    DAGGetJueSeMail(),
    DAGXiuliZB(),
    DAGBuyFuhuobi(),
    DAGBuyWuse(),
]


class DAGDailyTaskMaster(DAG):
    def __init__(self):
        super().__init__('主C每日任务', retry_mode=0)

    def _init_layer(self, ctx: DNFCtx):
        tasks = [
                    DAGBuyFuhuobi(),
                    DAGSutongGBL(),
                    DAGBuyTaila(),
                    DAGBuyStar(),
                    DAGGonghuiTask(),
                    DAGGonghuiMigong(),
                    SubDAGKPMerge(),
                    SubDAGHuizhangMerge(),
                    DAGGetAwardTask(),
                    DAGDailyQiandao(),
                    DAGGetZhanLingTask(),
                    DAGBuyJDC(),
                    DAGGetMXTMail(),
                    DAGShengMiShangDianBug(),
                    DAGGetPL10(),
                    ## DAGGetSangguoAward(),
                    ## DAGDailySailiyaXinyi(),
                    ## DAGDailyHuoYue(),
                ] + common_task

        self.add_layer(DAGAny2Town())
        for task in tasks:
            self.add_layer(task, conf=LayerConf(skip_err=True))
            self.add_layer(DAGAny2Town())


class DAGDailyTaskSecond(DAG):
    def __init__(self):
        super().__init__('副C每日任务', retry_mode=0)

    def _init_layer(self, ctx: DNFCtx):
        tasks = common_task + [
            # DAGBuyStar(),
            DAGStoreGoods(),
            DAGGonghuiMigong(),
            DAGShengMiShangDianBug(),
        ]

        self.add_layer(DAGAny2Town())
        for task in tasks:
            self.add_layer(task, conf=LayerConf(skip_err=True))
            self.add_layer(DAGAny2Town())


class DAGDailyTaskCommon(DAG):
    def __init__(self):
        super().__init__('普通角色日常任务')

    def _init_layer(self, ctx: DNFCtx):
        tasks = common_task + [
            DAGStoreGoods(),
            DAGGonghuiTask(),
        ]

        self.add_layer(DAGAny2Town())
        for task in tasks:
            self.add_layer(task, conf=LayerConf(skip_err=True))
            self.add_layer(DAGAny2Town())


class DAGGetSangguoAward(DAG):
    def __init__(self):
        super().__init__('三国活动领取', retry_mode=0)

    #
    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_HD))
        self.add_layer(ExecutorPicClick(HD_XDHD))
        self.add_layer(ExecutorTryPicClick(HD_SGHD))
        self.add_layer(ExecutorTryPicClick(HD_LQJL))
        self.add_layer(ExecutorTryPicClick(TY_QR))
        self.add_layer(ExecutorTryPicClick(TY_QR))


if __name__ == '__main__':
    init_auto_core(3)
    ctx = DNFCtx()
    # print(DAGDailyTaskMaster().run(ctx))

    DAGBuyWuse().run(DNFCtx())


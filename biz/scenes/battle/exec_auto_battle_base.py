import math
import os
import sys
import time

from auto_easy import Timeout
from auto_easy.global_log import logger
from auto_easy.models import Point, YoloItem, cvt_items2points
from auto_easy.models.ctx import DepInfo, Ctx
from biz.constant import DNFCC, COMMON_MODEL
from biz.dal.button import get_status_running, block_with_status
from biz.det_ai.detect import get_ai_result, loop_get_ai_result
from biz.det_ai.role import get_role
from biz.det_pic import XZDXC_DHXBX5, XZDXC_JZADGD1, WT_HSDD, ST_TSZFHAN, TY_CH, ST_STZSZAN, ST_TGFP, ST_TGJS, ST_FHCZ, \
    ST_LZFJ, ST_SD
from biz.models import AIItemBoss, YoloItemMonster, YoloItemRole, YoloItemGuidePost, AIItemGuidePostDSJ, \
    AIItemGuidePostLZ, AIItemGuidePostYD
from biz.models import ItemT
from biz.models.battle_his import conf_dir, HisBattleRecord, get_battle_his
from biz.models.ctx_dnf import DNFCtx
from biz.move.move_random import move_random
from biz.move.wheel import auto_change_wheel_status, get_wheel
from biz.scenes import ExecutorDep
from biz.scenes.battle.exec_battle_settle import ExecBattleSettle
from biz.scenes.battle.exec_resurrected_role import ExecResurrectedRole
from biz.scenes.battle.exec_turn_over_ward import ExecTurnOverWard
from biz.scenes.role_info.exec_get_role_info import ExecGetRoleInfo
from biz.skill.skill_mgr import get_skill_mgr
from biz.win_core import biz_auto, init_auto_core

battle_his_path = os.path.join(conf_dir, 'battle_his_records.pickle')


# logger.debug(f'历史战斗信息: {battle_his_path}')
class ExecAutoBattleMonsterBase(ExecutorDep):
    def __init__(self):
        super().__init__("打怪")

    @property
    def dep_info(self):
        return DepInfo(ai_includes=[ItemT.Role], ai_excludes=[])

    def _exec_optional(self, ctx: DNFCtx, attack_to=None) -> bool:
        self.battle_init(ctx)

        battle_to = Timeout(15)
        skill_mgr = get_skill_mgr(ctx)
        # get_skill_mgr(ctx).skill_attack.left_down()
        # if skill_mgr.skill_buff
        while battle_to.not_timeout():

            pass
            # 检测到移动图标，一直移动
            biz_auto().cur_yolo_name = COMMON_MODEL
            # ai_det = get_ai_result()
            # if ai_det.check(include=[YoloItemGuidePost]):
            #     break

            if self.check_exit(ctx):
                logger.info('命中退出条件，退出')
                break

            # 边平A边放技能
            logger.info('平A 2秒')
            skill_mgr.skill_attack.left_down()
            attack_to = Timeout(5)
            tmp_to = Timeout(2)
            while attack_to.not_timeout() and tmp_to.not_timeout():
                if biz_auto().exists_pics(ST_SD):
                    logger.info('受蹲,跳过平A')
                    break
                if self.exists_guidepost():
                    logger.info('检测到路标，延长平A时间')
                    tmp_to = Timeout(2)
                    skill_mgr.skill_attack.left_down()
                time.sleep(0.1)

            if self.check_exit(ctx):
                logger.info('命中退出条件，退出')
                break

            skill_mgr.skill_attack.left_up()
            time.sleep(0.1)

            logger.info("biz_auto().exists_pics([ST_LZFJ]): {}, click_times:{} ".format(
                biz_auto().exists_pics([ST_LZFJ]),skill_mgr.skill_50.click_times))
            if biz_auto().exists_pics([ST_LZFJ]) and skill_mgr.skill_50.click_times <= 2:
                logger.info('技能50')
                skill_mgr.release_skill_50()
            else:
                # 放两次技能
                to2 = Timeout(2)
                while to2.not_timeout():
                    if skill_mgr.skill_attack.is_usable():
                        break
                # 释放第一次技能
                skill_mgr.release_common_skill()
                # 如果没有路标，释放第二次技能
                if not self.exists_guidepost():
                    skill_mgr.release_common_skill()

            logger.info('结束一轮释放技能')


        skill_mgr.skill_attack.left_up()
        return True

    def exists_guidepost(self):
        ai_det = get_ai_result()
        posts = ai_det.get_items_by_cls(YoloItemGuidePost)
        if len(posts) <= 2:
            return False


        if ai_det.check(include=[AIItemGuidePostLZ]):
            return True

        if ai_det.check(include=[AIItemGuidePostDSJ]):
            return True

        if ai_det.check(include=[AIItemGuidePostYD]):
            return True
        return False


    def check_exit(self,ctx: DNFCtx):
        if not biz_auto().exists_pics([ST_STZSZAN]):
            return True
        if biz_auto().exists_pics([
            ST_TSZFHAN,
            ST_TGFP,
            ST_TGJS,
            ST_FHCZ
        ]):
            return True
        return False


    def battle_init(self, ctx: DNFCtx):
        # 重置状态
        get_skill_mgr(ctx).release_buff()
        get_skill_mgr(ctx).reset_room()

    # 打怪前置校验: 判断场景做特定化操作
    def battle_prepare(self, ctx: Ctx):
        return True
        pass





if __name__ == "__main__":
    # name(怪物-fydsyc)-type(怪物)-class(AIItemMonster)-mid_point(<744,246>)
    init_auto_core(2)
    ctx = DNFCtx()
    biz_auto().cur_yolo_name = COMMON_MODEL
    ExecGetRoleInfo().run(ctx)
    while True:
        ExecAutoBattleMonsterBase().run(ctx)

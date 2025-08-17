import random

from biz.constant import DNFCC, JOB_SFDSYC1
from biz.det_ai.detect import get_ai_result
from biz.det_pic import XZDXC_FYDSYC1T
from biz.models import YoloItemMonster, YoloItemRole
from biz.models.ctx_dnf import DNFCtx
from biz.move.wheel import get_wheel
from biz.scenes.battle.exec_battle_monster_base import ExecBattleMonsterBase
from biz.skill.skill_mgr import get_skill_mgr


class ExecBattleFSDSYC(ExecBattleMonsterBase):
    def __init__(self):
        super().__init__()
        self.name = '猫卡一图自定义战斗'

    def battle_init(self, ctx: DNFCtx):
        # 重置状态
        # skill_mgr_base.release_buff()
        get_skill_mgr(ctx).reset_room()

    def hit(self, ctx: DNFCtx) -> bool:
        # logger.debug(ctx.dxc_info)

        cond1 = ctx.dxc_info.name == XZDXC_FYDSYC1T or ctx.job_info.name == JOB_SFDSYC1 or ctx.battle_info.name == '猫卡一图战斗'
        cond2 = ctx.battle_info.room_number <= 1
        cond3 = get_skill_mgr(ctx).skill_50.is_usable()
        # logger.debug('{},{},{}'.format(cond1,cond2,cond3))
        if not (cond1 and cond2 and cond3):
            # logger.debug(f'自定义战斗, {cond1}, {cond2}, {cond3}')
            return False

        flag = get_ai_result().check(include=[YoloItemRole, YoloItemMonster])
        # logger.debug('{}'.format(flag))
        return flag

    def battle_prepare(self, ctx: DNFCtx):
        skill_mgr = get_skill_mgr(ctx)
        if not skill_mgr.skill_50.is_usable():
            # 觉醒不可用直接跳过
            return True
        # TODO: 根据职业来
        if ctx.role_info.cc == DNFCC.JS:
            if skill_mgr.get_skill('拔刀术'):
                get_wheel().move_right(random.randint(200, 250))
                skill_mgr.release_skill_by_name('拔刀术')
                # time.sleep(1)
                get_wheel().move_right(random.randint(200, 250))
                skill_mgr.release_skill_by_name('65_极神剑术')
                return True
        else:
            get_wheel().move_right(random.randint(350, 400))
        # if ctx.role_info.cc == DNFCC.DAHT:
        #     if skill_mgr.get_skill('无尽波动'):
        #         skill_mgr.release_skill_by_name('无尽波动')
        #         get_skill_mgr(ctx).release_skill_50()
        #         return True

        get_skill_mgr(ctx).release_skill_50()
        return True

import time

from auto_easy import logger
from auto_easy.models.ctx import Ctx
from biz.det_ai.detect import loop_get_ai_result
from biz.det_ai.role import get_role
from biz.det_pic import WT_NSHY
from biz.models import YoloItemMonster, YoloItemRole, YoloItemHintGroundTrap
from biz.models.ctx_dnf import DNFCtx
from biz.move.wheel import auto_change_wheel_status, get_wheel
from biz.scenes.battle.exec_battle_monster_base import ExecBattleMonsterBase, cal_target_with_monsters


class ExecBattleHSNY_Left3(ExecBattleMonsterBase):
    def __init__(self):
        super().__init__()
        self.name = '纳斯哈伊左三图打怪定制'

    def hit(self, ctx: DNFCtx) -> bool:
        logger.debug(f'{ctx.dxc_info}; {ctx.battle_info}')
        return ctx.dxc_info.name == WT_NSHY and ctx.battle_info.room_number == 3

    @auto_change_wheel_status
    def battle_prepare(self, ctx: Ctx):
        # 怪物在火焰上,拉开距离
        ai_det = loop_get_ai_result(include=[YoloItemMonster, YoloItemRole], to_sec=1)

        if not ai_det.check(include=[YoloItemRole, YoloItemMonster, YoloItemHintGroundTrap]):
            return True

        # 如果怪物在火焰上, 此时是无敌的,先拉开距离
        role = get_role(ai_det)
        monster = ai_det.get_item_by_cls(YoloItemMonster)
        traps = ai_det.get_items_by_cls(YoloItemHintGroundTrap)
        flag = any([trap.middle_point.get_distance(monster.middle_point) < 70 for trap in traps])
        if not flag:
            return True
        target_point = cal_target_with_monsters(role, [monster], both_dis=450, wall_width=10)
        get_wheel().move_start2end(role.middle_point, target_point, True)
        time.sleep(1)
        return False

    def get_distance(self, ctx: Ctx):
        # 因为怪物有利刃,靠的过近会被击退,这里在原来的基础上增加距离
        dis = super().get_distance(ctx)
        return dis + 100

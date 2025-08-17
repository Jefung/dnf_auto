import time

from auto_easy import logger, Timeout
from auto_easy.models.ctx import Ctx, DepInfo
from biz import constant
from biz.det_ai.detect import get_ai_result
from biz.det_ai.role import get_role
from biz.det_pic import WT_NSHY
from biz.models import YoloItemHintOpenDoor, YoloItemRole
from biz.models.ctx_dnf import DNFCtx
from biz.move.wheel import get_wheel, auto_change_wheel_status
from biz.scenes import ExecutorDep


class ExecOpenDoor(ExecutorDep):
    def __init__(self):
        super().__init__("机关开门")

    @property
    def dep_info(self):
        return DepInfo(
            ai_includes=[YoloItemHintOpenDoor, YoloItemRole]
        )

    def hit(self, ctx: Ctx) -> bool:
        # 优先复用10ms内检测结果
        ai_det = get_ai_result()
        if not ai_det.check(include=[YoloItemHintOpenDoor, YoloItemRole]):
            return False
        if len(ai_det.get_items_by_cls(YoloItemHintOpenDoor)) < 2:
            return False
        return True

    def hit_start(self, ctx: DNFCtx) -> bool:
        hit = ctx.battle_info.room_number == 1 and ctx.dxc_info.name == WT_NSHY
        if not hit:
            return False

        ai_res = get_ai_result()
        if not ai_res.check(include=[YoloItemHintOpenDoor, YoloItemRole]):
            return False
        return True

    @auto_change_wheel_status
    def _exec_optional(self, ctx: Ctx) -> bool:
        to = Timeout(10)
        while to.not_timeout():
            ai_res = get_ai_result()
            if ai_res.check(include=[YoloItemRole], exclude=[YoloItemHintOpenDoor]):
                logger.debug('开门完成')
                return True
            if not ai_res.check(include=[YoloItemHintOpenDoor, YoloItemRole]):
                logger.debug('未找到人物和开门机关,退出自定义策略')
                return False

            role = get_role(ai_res)
            hints = ai_res.get_items_by_cls(YoloItemHintOpenDoor)
            top_hint = min(hints, key=lambda item: item.middle_point.y)
            if top_hint.middle_point.y > 310:
                logger.debug('暂时只移动到上面的机关')
                return False
            cost = get_wheel().move_start2end(role.middle_point, top_hint.middle_point)
            if cost > 0.2:
                time.sleep(0.2)
            else:
                time.sleep(0.1)
        return False


if __name__ == '__main__':
    ctx = Ctx()
    ctx.dxc_info.name = constant.DXC_NSHY
    ExecOpenDoor().run(ctx)

from auto_easy import ItemT, Executor, logger
from auto_easy.models.ctx import Ctx
from biz.det_ai.detect import get_ai_result
from biz.det_pic import ST_FHCZ, ST_JWPAN, XDTX_JX, XDTX_FHCZ, TY_FH, ST_TSZFHAN
from biz.models.ctx_dnf import DNFCtx
from biz.win_core import biz_auto


class ExecBattleFinishV2(Executor):
    def __init__(self):
        super().__init__("战斗结束")

    def _hit_optional(self, ctx: Ctx) -> bool:
        pic_det = biz_auto().find_pics_simple([ST_FHCZ, ST_JWPAN, XDTX_JX, XDTX_FHCZ, TY_FH, ST_TSZFHAN])
        logger.debug(pic_det)

        if pic_det.check(includes=[ST_TSZFHAN]):
            return False

        if pic_det.check(includes=[XDTX_JX]):
            return True
        if pic_det.check(includes=[XDTX_FHCZ]):
            return True
        if pic_det.check(includes=[TY_FH]):
            return True
        if pic_det.check(includes=[ST_FHCZ]):
            return True
        # ai_det = get_ai_result()
        # if pic_det.check(includes=[ST_FHCZ], excludes=[ST_JWPAN]) and ai_det.check(exclude=[ItemT.Goods]):
        #     return True
        return False

    def _exec_optional(self, ctx: Ctx) -> bool:
        return True


class ExecFirstRoomFinishV2(Executor):
    def __init__(self):
        super().__init__("猫卡一图结束")

    def _hit_optional(self, ctx: DNFCtx) -> bool:
        # return DepInfo(
        #     ai_includes=[ItemT.GuidePost, ItemT.Role],
        #     ai_excludes=[ItemT.Goods, ItemT.Monster],
        # )
        if ctx.battle_info.room_number > 1:
            return True
        ai_det = get_ai_result()
        if ai_det.check(include=[ItemT.GuidePost, ItemT.Role], exclude=[ItemT.Goods, ItemT.Monster]):
            return True
        return False

    def _exec_optional(self, ctx: Ctx) -> bool:
        return True

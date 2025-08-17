from auto_easy import logger
from auto_easy.dag.executor import Executor
from auto_easy.models.ctx import Ctx
from biz.models.ctx_dnf import DNFCtx
from biz.scenes.battle.exec_battle_monster_base import ExecBattleMonsterBase
from biz.scenes.battle.exec_black_screen import ExecBlackScreen
from biz.scenes.battle.exec_move_to_next_room import ExecMove2NextRoom


class ExecAddRoomNumber(Executor):
    def __init__(self):
        super().__init__("房间号加一")

    def _hit_optional(self, ctx: Ctx) -> bool:
        if len(ctx.exec_his) <= 2:
            return False

        # logger.debug('his exec: {}'.format([exec.name for exec in ctx.exec_his[-10:]]))
        # logger.debug('his exec: {}'.format(ctx.exec_next.name if ctx.exec_next else 'None'))

        # 只有准备进入打怪才会触发
        if not isinstance(ctx.exec_next, ExecBattleMonsterBase):
            return False

        filter_executors = []
        cls_list = [ExecBattleMonsterBase, ExecMove2NextRoom]
        for e in ctx.exec_his + [ctx.exec_next]:
            is_in_list = any(isinstance(e, class_item) for class_item in cls_list)
            if is_in_list:
                filter_executors.append(e)

        # 只有第一次触发打怪计算
        if len(filter_executors) < 2:
            return False
        flag = isinstance(filter_executors[-1], ExecBattleMonsterBase) and not isinstance(filter_executors[-2],
                                                                                          ExecBattleMonsterBase)
        if not flag:
            return False

        merged_executors = []
        for executor in filter_executors:
            if not merged_executors or type(merged_executors[-1]) != type(executor):
                merged_executors.append(executor)

        # logger.debug('merged_executors: {}'.format([exec.name for exec in merged_executors]))

        # 命中条件 [打怪 -> 进入下个房 -> 黑屏（废弃） -> 打怪]
        if len(merged_executors) < 3:
            return False

        flag = (
                isinstance(merged_executors[-3], ExecBattleMonsterBase) and
                isinstance(merged_executors[-2], ExecMove2NextRoom) and
                # isinstance(merged_executors[-2], ExecBlackScreen) and
                isinstance(merged_executors[-1], ExecBattleMonsterBase)
        )
        return flag

    def _exec_optional(self, ctx: DNFCtx) -> bool:
        if ctx.battle_info.room_number == 0:
            logger.debug("[房间号加一] 房间号为0, 初始化为1")
            ctx.battle_info.room_number = 1
        ctx.battle_info.room_number += 1
        logger.debug("[房间号加一] 当前房间号: {}".format(ctx.battle_info.room_number))
        return True

    def reset(self, ctx: DNFCtx):
        ctx.battle_info.room_number = 1


if __name__ == '__main__':
    ctx = DNFCtx()
    ctx.exec_his = [
        ExecBattleMonsterBase(),
        # ExecBattleMonsterBase(),
        ExecMove2NextRoom(),
        ExecBlackScreen(),
        # ExecBattleMonsterBase(),
        # ExecBattleMonsterBase(),
    ]
    ExecAddRoomNumber().run(ctx)
    logger.info(ctx.battle_info.room_number)

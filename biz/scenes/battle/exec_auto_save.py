import time

from auto_easy.dag.executor import Executor
from biz.models.ctx_dnf import DNFCtx
from biz.win_core import biz_auto, init_auto_core


class ExecAutoSave(Executor):
    def __init__(self):
        super().__init__("战斗过程截图")

    def _hit_optional(self, ctx: DNFCtx) -> bool:
        # logger.debug(f'{ctx.battle_info.auto_save_interval}, {time.time() - ctx.battle_info.auto_save_last_time}')
        if ctx.battle_info.auto_save_interval <= 0:
            return False
        if ctx.battle_info.auto_save_interval < time.time() - ctx.battle_info.auto_save_last_time:
            return True
        return False

    def _exec_optional(self, ctx: DNFCtx) -> bool:
        ctx.battle_info.auto_save_last_time = time.time()
        filename = '战斗截图_{}'.format(ctx.dxc_info.dxc_sub_map)
        biz_auto().save(filename)
        return True


if __name__ == '__main__':
    init_auto_core(1)
    ctx = DNFCtx()
    ctx.battle_info.auto_save_interval = 0
    time.sleep(2)
    ExecAutoSave().run(ctx)
    ExecAutoSave().run(ctx)

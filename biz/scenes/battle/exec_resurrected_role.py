from auto_easy.models.ctx import DepInfo
from biz.click import click_with_pics_name
from biz.det_pic import ST_TSZFHAN
from biz.models.ctx_dnf import DNFCtx
from biz.scenes import ExecutorDep
from biz.skill.skill_mgr import get_skill_mgr
from biz.win_core import init_auto_core


class ExecResurrectedRole(ExecutorDep):
    def __init__(self):
        super().__init__("提示复活")

    @property
    def dep_info(self):
        return DepInfo(
            pic_includes=[ST_TSZFHAN]
        )

    def _exec_optional(self, ctx: DNFCtx) -> bool:
        # TODO: 按Executor设计优化
        ok = click_with_pics_name([ST_TSZFHAN])
        get_skill_mgr(ctx).reset_skill()
        return ok


if __name__ == '__main__':
    init_auto_core(1)
    print(ExecResurrectedRole().hit(DNFCtx()))

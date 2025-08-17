from auto_easy import logger
from auto_easy.models.ctx import DepInfo
from biz.det_ai.detect import get_ai_result
from biz.models import YoloItemHintRemoteMonster, YoloItemRole
from biz.models.ctx_dnf import DNFCtx
from biz.move.wheel import get_wheel
from biz.scenes import ExecutorDep


class ExecMove2RemoteMonster(ExecutorDep):
    def __init__(self):
        super().__init__("移动到远程怪物")

    @property
    def dep_info(self):
        return DepInfo(
            ai_includes=[YoloItemRole, YoloItemHintRemoteMonster],
        )

    def _exec_optional(self, ctx: DNFCtx) -> bool:
        ai_res = get_ai_result()
        hint = ai_res.get_item_by_cls(YoloItemHintRemoteMonster)
        if hint is None:
            return False
        if hint.in_right():
            logger.info('[移动] 向右边移动600')
            get_wheel().move_right(800)
        else:
            logger.info('[移动] 向左边移动600')
            get_wheel().move_left(800)
        # TODO: 移动到看到怪物
        return True


if __name__ == '__main__':
    pass

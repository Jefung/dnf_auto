from auto_easy.models.ctx import DepInfo, Ctx
from biz.click import *
from biz.det_pic import ZBXL_TXBWXLZT, ZBXL_XLCDZDZB, ZBXL_XLWCHDTCCH
from biz.models.ctx_dnf import DNFCtx
from biz.scenes import ExecutorDep


class ExecRepairEquipment(ExecutorDep):
    def __init__(self):
        super().__init__("头像变为修理状态")

    @property
    def dep_info(self):
        return DepInfo(
            pic_includes=[ZBXL_TXBWXLZT]
        )

    def _exec_optional(self, ctx: DNFCtx) -> bool:
        # TODO: 按Executor设计优化
        # click_with_pics_name(["头像变为修理状态", "修理穿戴中的装备", "修理完成后的退出叉号"])
        # repair_equipment()
        if not pic_det_and_click(ZBXL_TXBWXLZT, before_sleep_ms=300, after_sleep_ms=300):
            return False
        if not pic_det_and_click(ZBXL_XLCDZDZB, before_sleep_ms=300, after_sleep_ms=1000):
            return False
        if not pic_det_and_click(ZBXL_XLWCHDTCCH, before_sleep_ms=300, after_sleep_ms=300):
            return False
        return True


if __name__ == '__main__':
    ExecRepairEquipment().run(Ctx())

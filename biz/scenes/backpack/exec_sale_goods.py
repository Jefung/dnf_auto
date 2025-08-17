from datetime import time

from auto_easy import Executor, logger
from biz.det_pic import *
from biz.models.ctx_dnf import DNFCtx
from biz.win_core import biz_auto


class ExecutorZBOption(Executor):
    def __init__(self, options: list[bool]):
        super().__init__('装备选项')
        self.options = options

    def _exec_optional(self, ctx: DNFCtx) -> bool:
        time.sleep(1)

        def def_f():
            biz_auto().save('装备选项')
            pics = [BB_ZBXXYX, BB_ZBXXWX]
            det = biz_auto().loop_find_pics(pics, to=1)
            boxes = det.get_boxes(sort_mode=1, dis_err=20)
            return boxes

        boxes = def_f()
        if len(boxes) != len(self.options):
            time.sleep(3)
            boxes = def_f()

        if len(boxes) != len(self.options):
            logger.error('识别框数（{}）与选项数不匹配（{}）'.format(len(boxes), len(self.options)))
            # 这里默认成功
            return True

        for i, opt in enumerate(self.options):
            box = boxes[i]
            cur_choice = box.parent_name == BB_ZBXXYX
            if opt == cur_choice:
                continue
            logger.info('点击装备选项({}-{})： {}'.format(i + 1, opt, box))
            biz_auto().left_click_in_box(box, af_sleep=0.5)

        return True

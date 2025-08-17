import random
import time

from auto_easy import set_env, Box, Direction, Ctx
from auto_easy.dag.dag import EmptyDAG
from auto_easy.dag.executor import Executor, ExecutorPicClick, ExecutorPicDet, ExecutorPicClickAndWaitDisappear
from auto_easy.dag.executor import ExecutorTryPicClick
from auto_easy.dag.layer import DAGLayerSwitch
from auto_easy.utils import logger
from biz.det_pic import ZJM_SZAN, YXSZ_XZJS, XZJS_XZJS, XZJS_PLTB, XZJS_KSYX, XZJS_HSPL100
from biz.models.ctx_dnf import DNFCtx
from biz.scenes import DAGAny2Town
from biz.win_core import biz_auto

dag_town_2_role_choose = EmptyDAG('城镇进入角色选择页面')
dag_town_2_role_choose.add_layer(ExecutorPicClick(ZJM_SZAN))
dag_town_2_role_choose.add_layer(ExecutorPicClick(YXSZ_XZJS))
dag_town_2_role_choose.add_layer(ExecutorTryPicClick(YXSZ_XZJS))
dag_town_2_role_choose.add_layer(ExecutorPicDet(XZJS_XZJS, det_to=15))
dag_town_2_role_choose.add_layer(ExecutorPicDet(XZJS_PLTB, det_to=15))

dag_enter_role_choose = EmptyDAG('进入角色选择页面')
dag_enter_role_choose.add_layer(
    DAGLayerSwitch(executors=[
        ExecutorPicDet(XZJS_XZJS, det_to=1),
        dag_town_2_role_choose,
    ])
)


class ExecChooseRole(Executor):
    def __init__(self, role_number=1, need_reset=False, need_pl=True):
        super().__init__("选择角色")
        if role_number <= 0:
            raise ValueError("role_number must be greater than 0")
        self.role_number = role_number
        self.need_reset = need_reset
        self.need_pl = need_pl

    def _hit_optional(self, ctx: DNFCtx) -> bool:
        return dag_enter_role_choose.run(ctx)

    def _exec_optional(self, ctx: DNFCtx) -> bool:
        logger.info(f'[选择角色] 选择第{self.role_number}位角色')
        # 选择角色页面出来时，可能会存在角色没渲染情况
        if not biz_auto().loop_find_pics(XZJS_PLTB, to=5).is_detected:
            return False
        time.sleep(0.5)

        def click_first_pltb():
            mdet = biz_auto().find_pics_simple(XZJS_PLTB)
            boxes = mdet.get_boxes(sort_mode=1)
            if len(boxes) == 0:
                return
            biz_auto().left_click_in_box(boxes[0], bf_sleep=1, af_sleep=2)

        if self.need_reset:
            logger.info(f'[选择角色] 拖动到最上面')
            click_first_pltb()
            biz_auto().simple_mouse_move(409, 267, distance=50, direction=Direction.DOWN)
            time.sleep(1)
            click_first_pltb()
            biz_auto().wheel_move(False, 50)
            time.sleep(1)
            click_first_pltb()

        total_cnt = 0
        target_box = None
        first_line = None
        while True:
            mdet = biz_auto().find_pics_simple(XZJS_PLTB)
            boxes = mdet.get_boxes(sort_mode=1)
            group_boxes = mdet.get(XZJS_PLTB).group_boxes(dis_err=20)
            if len(group_boxes) == 0:
                logger.error('[选择角色] 识别到的角色数量异常')
                return False

            # 只有一行, 表示在第一页, 作为新增, 其余取第二行
            if len(group_boxes) == 1:
                new_cnt = len(group_boxes[0])
            else:
                new_cnt = len(group_boxes[1])
            if len(group_boxes) == 3:
                for row in group_boxes:
                    print(len(row))
                biz_auto().show(boxes)

            total_cnt += new_cnt
            logger.debug(f'total({total_cnt}), add({new_cnt});  box_len : {len(boxes)}; rows: {len(group_boxes)}')
            if total_cnt >= self.role_number:
                target_box = boxes[-(total_cnt - self.role_number + 1)]
                break

            if first_line is None:
                first_line = group_boxes[0]
            else:
                if len(group_boxes[-1]) < len(first_line):
                    logger.debug('最后一行的角色数量({})比第一行角色数量({})少, 全部遍历完'.format(
                        len(group_boxes[-1]),
                        len(first_line)))
                    break

            has_more = False
            # 先向下滑动,判断是不是已经没有角色了，为了避免下滑失败，这里引入重试
            logger.debug('[选择角色] 向下滑动')
            for i in range(5):
                logger.debug('[选择角色] 向下滑动, 第{i}次'.format(i=i))
                rd = random.randint(25, 25)
                target_x, target_y = 409 + rd, 267 + rd
                biz_auto().left_click(target_x, target_y, af_sleep=0.5)
                biz_auto().simple_mouse_move(target_x, target_y, distance=30, direction=Direction.UP)
                time.sleep(2)

                tmp_boxes = biz_auto().find_pics(XZJS_PLTB).get_boxes(sort_mode=1)
                if len(tmp_boxes) == 0:
                    logger.error('[选择角色] 识别到的角色数量异常')
                    return False

                biz_auto().wheel_move(True, 20)

                # 下滑后最后一个图标还是没有变化,表示已经没有角色
                if abs(boxes[-1].y1 - tmp_boxes[-1].y1) >= 5:
                    logger.debug('下滑后最后一个疲劳图标发生变化，表示还有角色')
                    has_more = True
                    break

            if not has_more:
                logger.info('没有更多角色，跳出')
                break

            logger.debug('[选择角色] 点击左下角第一个角色')
            biz_auto().left_click_in_box(Box(49, 326, 83, 350), af_sleep=2)

        if not target_box:
            logger.error("要选择的角色超过已有数量: {} > {}".format(self.role_number, total_cnt))
            return False

        mdet = biz_auto().find_pics_simple(XZJS_HSPL100)
        no_pl = target_box.get_mid_point().is_nearby_with_points(
            [box.get_mid_point() for box in mdet.boxes],
            x_radius=30,
            y_radius=30,
        )
        if self.need_pl and no_pl:
            logger.debug(f'角色{self.role_number}没有体力, 点击<跳过>')
            ctx.role_info.no_pl = True
            return True

        biz_auto().left_click_in_box(box=target_box, af_sleep=1)

        ok = ExecutorPicClickAndWaitDisappear(XZJS_KSYX, wait_to=60, check_interval=5).run(ctx)
        if not ok:
            return False

        return DAGAny2Town().run(ctx)


def debug_change_role(prefix, start, end, need_pl=False):
    set_env('window_prefix', prefix)
    biz_auto()
    for i in range(start, end):
        ctx = DNFCtx()
        executor = ExecChooseRole(i, need_reset=True, need_pl=need_pl)
        if not executor.run(ctx) and not ctx.role_info.no_pl:
            break
    pass


if __name__ == '__main__':
    set_env('window_prefix', 'Phone-VB')
    biz_auto()
    ctx = Ctx()
    # debug_change_role('Phone-a7',7,14,need_pl=True)
    ok = ExecutorPicClickAndWaitDisappear(XZJS_KSYX, wait_to=60, check_interval=5).run(ctx)
    if not ok:
        pass

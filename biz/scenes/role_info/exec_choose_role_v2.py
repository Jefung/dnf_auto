import time

from auto_easy import Direction
from auto_easy.dag.dag import EmptyDAG
from auto_easy.dag.executor import Executor, ExecutorPicClick, ExecutorPicDet, ExecutorPicClickAndWaitDisappear
from auto_easy.dag.executor import ExecutorTryPicClick
from auto_easy.dag.layer import DAGLayerSwitch
from auto_easy.utils import logger
from biz.constant import DNFCC
from biz.det_pic import ZJM_SZAN, YXSZ_XZJS, XZJS_XZJS, XZJS_PLTB, XZJS_KSYX, XZJS_HSPL100, XZJS_FYBZ
from biz.models.ctx_dnf import DNFCtx
from biz.scenes import DAGAny2Town
from biz.win_core import biz_auto, init_auto_core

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


class ExecChooseRoleV2(Executor):
    def __init__(self, need_reset=False, need_pl=True):
        super().__init__("选择角色(翻页)")

        self.need_reset = need_reset
        self.need_pl = need_pl

    def _hit_optional(self, ctx: DNFCtx) -> bool:
        if not biz_auto().find_pics_simple([XZJS_XZJS]).is_detected:
            logger.info('未在城镇或者选择角色页面，启动异常处理')
            DAGAny2Town().run(ctx)
        return dag_enter_role_choose.run(ctx)

    def _exec_optional(self, ctx: DNFCtx) -> bool:
        # logger.info(f'[选择角色] 选择第{self.role_number}位角色')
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

        prev_role_num = ctx.role_info.sn

        total_cnt = 0
        target_box = None
        target_sn = None
        first_box = None

        # 翻页遍历
        while True:
            mdet = biz_auto().find_pics_simple(XZJS_PLTB, sim=0.85)

            group_boxes = mdet.get(XZJS_PLTB).group_boxes(dis_err=20)
            logger.debug(mdet)
            logger.debug(group_boxes)
            if len(group_boxes) == 0:
                logger.error('[选择角色] 识别到的角色数量异常')
                return False

            no_pl_mdet = biz_auto().find_pics_simple(XZJS_HSPL100)
            no_pl_points = [box.get_mid_point() for box in no_pl_mdet.boxes]

            role_boxes = group_boxes[-1]
            first_box = role_boxes[0]

            for idx, box in enumerate(role_boxes):
                total_idx = total_cnt + idx + 1
                logger.debug(f'校验第{total_idx}位角色')
                # 已经遍历过
                if total_idx <= prev_role_num:
                    continue

                if self.need_pl:
                    no_pl = box.get_mid_point().is_nearby_with_points(
                        no_pl_points,
                        x_radius=30,
                        y_radius=30,
                    )
                    # 无疲劳跳过
                    if no_pl:
                        logger.info(f'角色({total_idx})无疲劳跳过')
                        continue
                target_box = box
                target_sn = total_idx
                break

            total_cnt += len(role_boxes)
            if target_box is not None:
                logger.info(f'找到目标角色, num={target_sn}, box={target_box}')
                break

            mdet = biz_auto().loop_find_pics(XZJS_FYBZ, to=2)
            if not mdet.is_detected:
                logger.info(f'没有下一页，遍历完成')
                break

            logger.debug('[选择角色] 点击左下角第一个角色')
            biz_auto().left_click_in_box(first_box.copy(y=30), af_sleep=2)

        if target_box is None:
            logger.info('没有更多角色，跳出并进入具体游戏页面')
            ok = ExecutorPicClickAndWaitDisappear(XZJS_KSYX, wait_to=60, check_interval=5).run(ctx)
            # if not ok:
            #     return False
            return False

        ctx.role_info.sn = target_sn

        logger.info(f'点击目标角色, num={target_sn}, box={target_box}')
        biz_auto().left_click_in_box(box=target_box, af_sleep=1)

        ok = ExecutorPicClickAndWaitDisappear(XZJS_KSYX, wait_to=60, check_interval=5).run(ctx)
        if not ok:
            return False
        logger.info('切换角色，清空技能和角色信息')
        ctx.role_info.cc = DNFCC.DFT
        ctx.role_info.match_skills = []
        return DAGAny2Town().run(ctx)


def change_role_and_proc(start, end, proc_func, need_pl=False):
    ctx = DNFCtx()
    ctx.role_info.sn = start - 1
    for i in range(start, end + 1):
        ok = ExecChooseRoleV2(need_reset=False, need_pl=need_pl).run(ctx)
        if not ok:
            biz_auto().save('角色切换失败')
            logger.error('角色切换失败，退出，不再执行下个角色')
            return False
        ok = proc_func(ctx)
        if not ok:
            logger.error('角色执行失败，退出，不再执行下个角色')
            return False
    logger.info(f'角色[{start}-{end}]执行完成')
    return True


def debug_change_role_v2(start, end, need_reset=False, need_pl=False):
    ctx = DNFCtx()
    ctx.role_info.sn = start - 1
    for i in range(start, end):
        executor = ExecChooseRoleV2(need_reset=need_reset, need_pl=need_pl)
        if not executor.run(ctx):
            break
    pass


if __name__ == '__main__':
    init_auto_core(3)
    debug_change_role_v2(9, 15)
    # ctx = DNFCtx()
    # ctx.role_info.sn = 14
    # ok = ExecChooseRoleV2(need_pl=True).run(ctx)
    # print(ok)

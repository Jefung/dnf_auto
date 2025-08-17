import random
import time

from auto_easy import Executor, Ctx, sleep_with_rand
from auto_easy.utils import logger
from auto_easy.utils.queue_util import TimeSortedQueue
from biz.det_ai.role import det_role
from biz.models.ctx_dnf import DNFCtx
from biz.move.wheel import auto_change_wheel_status, get_wheel
from biz.win_core import biz_auto

move_degree = [0, 45, 90, 135, 180, 225, 270, 315]

random_move_queue = TimeSortedQueue(10)


@auto_change_wheel_status
def move_random(min_sec=1, max_sec=2):
    # 如果最近3秒随机移动过，则在上次移动的方向上顺时针走45度
    his = random_move_queue.get_all(10000)
    if len(his) > 0:
        last_direction = his[0]
        last_index = move_degree.index(last_direction)
        direction = move_degree[(last_index + 1) % len(move_degree)]
        # logger.debug("[移动] 上次随机移动方向: {}".format(last_direction))
    else:
        direction = gen_random_move_direction()

    random_move_queue.put(direction)
    get_wheel().move_with_degree(direction)
    logger.info("[移动] 随机移动，本次方向: {}".format(direction))
    time.sleep(random.uniform(min_sec, max_sec))
    get_wheel().stop_move()


def move_left_right(min_sec=1, max_sec=2):
    prev_is_right = get_wheel().forward_right
    if prev_is_right:
        get_wheel().move_with_degree(180)
    else:
        get_wheel().move_with_degree(0)
    time.sleep(random.uniform(min_sec, max_sec))


@auto_change_wheel_status
def move_up(min_sec=0.5, max_sec=1):
    get_wheel().move_with_degree(270)
    logger.info("[移动] 向上移动")
    time.sleep(random.uniform(min_sec, max_sec))


def gen_random_move_direction():
    # 如果之前是往右移动，则优先随机往左边移动
    move_left = get_wheel().forward_right
    # 如果人物在偏下方，则优先往上分移动
    move_up = True
    role = det_role()
    if role is not None:
        if role.middle_point.y < biz_auto().height / 2:
            move_up = False
    target = 0
    if move_left:
        target = 225 if move_up else 135
    else:
        target = 315 if move_up else 45
    return target


def move_random_with_duration():
    his = random_move_queue.get_all(2000)
    if len(his) > 0:
        return True
    move_random()


class ExecutorMoveRandom(Executor):
    def __init__(self, min_sec=1, max_sec=2, af_sleep=0):
        self.min_sec = min_sec
        self.max_sec = max_sec
        self.af_sleep = af_sleep
        super().__init__("随机移动")

    def _hit_optional(self, ctx: DNFCtx) -> bool:
        return True

    def _exec_optional(self, ctx: Ctx) -> bool:
        move_random(self.min_sec, self.max_sec)
        sleep_with_rand(self.af_sleep)
        return True


if __name__ == '__main__':
    move_random()
    move_random()
    move_random()
    move_random()
    move_random()
    time.sleep(5)
    move_random()
    move_random()
    move_random()
    move_random()
    move_random()
    move_random()
    move_random()

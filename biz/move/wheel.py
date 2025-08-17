import functools
import math
import random
import time
from typing import List

from auto_easy import Timeout, logger, Point, set_env, rand_int_in_time_range
from biz import conf
from biz.constant import *
from biz.models.common import YoloItemWheel
from biz.win_core import biz_auto, init_auto_core

wheel_radius = int((WHEEL_RIGHT_LOW_X - WHEEL_LEFT_TOP_X) / 2)


class Wheel:
    def __init__(self, x, y, radius):
        pass
        self.status_left_up = True
        self.middle_point = Point(x, y, '轮盘中心点')
        self.radius = radius
        self.radius_min_prop = 70
        self.radius_max_prop = 100
        self.click_area_width = 14
        self.click_area_height = 14
        self.status_left_down = False
        self.forward_right = True
        self.adjust_forward_ts = time.time()

    def stop_move(self):
        # logger.debug("[移动] stop_move")
        biz_auto().left_up()
        time.sleep(0.001)
        self.status_left_down = False

    def _mouse_left_down(self, point: Point):
        if True:
            # logger.debug(f'左键点击：{point.x}, {point.y}')
            biz_auto().left_down(point.x, point.y)
            self.status_left_down = True

    # @timeit_decorator
    def move_start2end(self, start_point: Point, end_point: Point, wait=False) -> int:
        # 获取两点之间的角度和距离
        degree = start_point.calculate_angle(end_point)
        cost = cal_time(start_point, end_point)

        self.move_with_degree(degree)
        if wait:
            time.sleep(cost)
            self.stop_move()
        return cost

    def move_with_points(self, points: List[Point]):
        for p1, p2 in zip(points[:-1], points[1:]):
            cost = self.move_start2end(p1, p2)
            time.sleep(cost)

    def move_right(self, dis=100, wait=True):
        self.move_start2end(
            start_point=Point(0, 100),
            end_point=Point(dis, random.randint(100, 100)),
            wait=wait
        )

    def move_left(self, dis, wait=True):
        self.move_start2end(
            start_point=Point(dis, 100),
            end_point=Point(0, random.randint(80, 120)),
            wait=wait
        )

    # 指定角度移动
    def move_with_degree(self, degree):
        # logger.debug("[移动]: {}({})".format(get_direction(degree), int(degree)))
        # 计算半径，引入随机化
        random_number = rand_int_in_time_range(self.radius_min_prop, self.radius_max_prop, 5) / 100
        r = self.radius * random_number

        if degree <= 90 or degree >= 270:
            if not self.forward_right:
                logger.debug("[移动] 位移转向: 左向右")
            self.forward_right = True
        else:
            if self.forward_right:
                logger.debug("[移动] 位移转向: 右向左")
            self.forward_right = False

        # 计算轮盘点击位置
        radian = math.radians(degree)
        click_x = self.middle_point.x + r * math.cos(radian) + random.randint(-int(self.click_area_width / 2),
                                                                              int(self.click_area_width / 2))
        click_y = self.middle_point.y + r * math.sin(radian) + random.randint(-int(self.click_area_height / 2),
                                                                              int(self.click_area_height / 2))
        click_point = Point(int(click_x), int(click_y), '轮盘点击位置')
        self._mouse_left_down(point=click_point)

    def adjust_forward(self, start: Point, end: Point):

        if abs(start.x - end.x) <= 20:
            logger.debug("调整转向: 距离过近不调整")
            return

        forward_right = (end.x - start.x) > 0
        if self.forward_right == forward_right and time.time() - self.adjust_forward_ts < 2:
            return

        self.adjust_forward_ts = time.time()
        if forward_right:
            # logger.debug("调整转向: 左->右")
            self.move_with_degree(0)
        else:
            # logger.debug("调整转向: 右->左")
            self.move_with_degree(180)
        time.sleep(0.05)
        self.stop_move()

    @staticmethod
    @functools.lru_cache
    def new_with_cache(x, y, r):
        logger.debug(f'init wheel: {x},{y},{r}')
        wheel = Wheel(
            x=int(x),
            y=int(y),
            radius=int(r),
        )
        return wheel




@functools.lru_cache(maxsize=None)
def get_wheel():
    to = Timeout(3)
    while to.not_timeout():
        yolo_wheel = biz_auto().yolo_predict('轮盘').get_item_by_cls(YoloItemWheel)
        logger.debug(f'yolo_wheel: {yolo_wheel}')
        if yolo_wheel:
            conf.save_config_with_kv('轮盘配置',{'x': yolo_wheel.middle_point.x,'y': yolo_wheel.middle_point.y})
            break
            # print(load_config_by_key('key1',-1))
        # time.sleep(0.1)

    wheel_conf = conf.load_config_by_key('轮盘配置', None)
    logger.debug(f'基于配置初始化轮盘信息: {wheel_conf}')
    if wheel_conf is None:
        raise Exception('基于Yolo模型无法识别到轮盘')
    return Wheel.new_with_cache(wheel_conf['x'], wheel_conf['y'], 55)



def auto_change_wheel_status(func):
    def wrapper(*args, **kwargs):
        # 执行函数A
        get_wheel().stop_move()
        try:
            # 调用被装饰的函数，并获取返回结果
            result = func(*args, **kwargs)
            # 执行函数B
            get_wheel().stop_move()
            return result
        except:
            # 如果被装饰函数出现异常，依然执行函数B
            get_wheel().stop_move()
            raise

    return wrapper


def get_direction(degree):
    """
    根据输入的角度值返回对应的方向字符串。

    参数:
    degree (int): 角度值，范围是0 - 359。

    返回:
    str: 表示方向的字符串，例如"向右"、"向左"等。
    """
    degree %= 360  # 确保角度在0-359范围内，处理超出范围的输入情况
    if 340 <= degree or degree < 20:
        return "向右"
    elif 20 <= degree < 70:
        return "右上角"
    elif 70 <= degree < 110:
        return "向下"
    elif 110 <= degree < 160:
        return "左下角"
    elif 160 <= degree < 200:
        return "向左"
    elif 200 <= degree < 250:
        return "左上角"
    elif 250 <= degree < 290:
        return "向上"
    elif 290 <= degree < 340:
        return "右上角"


def in_range_x(degree, min_x, max_x):
    if not (0 <= min_x <= max_x <= 90):
        raise Exception(f'invalid range,({min_x}, {max_x})')
    if min_x <= degree <= max_x:
        return True
    if 180 - max_x <= degree <= 180 - min_x:
        return True
    if 180 + min_x <= degree <= 180 + max_x:
        return True
    if 360 - max_x <= degree <= 360 - min_x:
        return True


def cal_time(start_point, end_point, speed_rate=0.39):
    degree = start_point.calculate_angle(end_point)
    distance = start_point.get_distance(end_point)
    base_speed = 0
    if in_range_x(degree, 0, 11):  # 水平移动
        base_speed = 320
    elif in_range_x(degree, 10, 35):
        base_speed = math.sqrt(275 ** 2 + 170 ** 2)
    elif in_range_x(degree, 35, 60):
        base_speed = math.sqrt(280 ** 2 + 220 ** 2)
    elif in_range_x(degree, 60, 85):
        base_speed = math.sqrt(230 ** 2 + 160 ** 2)
    elif in_range_x(degree, 80, 90):  # 垂直移动
        base_speed = 220
    else:
        # 默认不会走到
        base_speed = math.sqrt(380 ** 2 + 260 ** 2)
    return distance / (base_speed * (1 + speed_rate))


if __name__ == '__main__':
    init_auto_core(1)
    get_wheel()
    # set_env('window_prefix', 'Phone-VB')
    # logger.debug('-----')
    # get_wheel().move_with_degree(180)
    # time.sleep(1)
    # get_wheel().stop_move()

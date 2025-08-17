import random
import time
from abc import abstractmethod

from auto_easy import Box
from biz.win_core import biz_auto


class SkillBase:
    def __init__(self, name, click_box: Box):
        self.name = name
        self.click_box = click_box
        self.click_times = 0

    def reset(self):
        self.click_times = 0

    @abstractmethod
    def is_usable(self):
        pass

    def not_usable(self):
        return not self.is_usable()

    def click(self, times=1, sleep_ms=100):
        for i in range(times):
            point = self.click_box.get_rand_point()
            biz_auto().left_click(point.x, point.y, af_sleep=sleep_ms / 1000)
        self.click_times += 1

    def __str__(self):
        return "技能({})".format(self.name)


class SkillEmpty(SkillBase):
    def __init__(self):
        super().__init__(name='空技能', click_box=Box(0, 0, 0, 0))

    def click(self, times=1, sleep_ms=100):
        self.click_times += 1
        pass

    def is_usable(self):
        return True


class SkillEmptyUsable(SkillEmpty):
    def is_usable(self):
        return False


class SkillBuff(SkillBase):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def is_usable(self):
        skill_color_buff = '9EB4A0-302F27'
        return biz_auto().find_color(skill_color_buff, box=self.click_box)

    def click(self, times=1, sleep_ms=100):
        start_point = self.click_box.get_rand_point()
        y_dis = random.randint(-80, -45)
        x_dis = random.randint(-10, 10)
        end_point = start_point.gen_point(x_dis, y_dis)
        biz_auto().mouse_move(start_point.x, start_point.y, end_point.x, end_point.y, steps=5,
                              base_delay=0.001)
        time.sleep(0.2)
        self.click_times += 1


class SkillCommon(SkillBase):
    def is_usable(self):
        skill_color_yellow = 'DCC151-0D174D'
        return biz_auto().find_color(skill_color_yellow, box=self.click_box)


class Skill50(SkillBase):
    def is_usable(self):
        skill_color_50 = 'CE9338-263832'  # 觉醒可用时的颜色

        skill_color_50_v2 = 'C285B8-2B263D'  # 释放觉醒时如果需要持续按，颜色会不太一样
        return biz_auto().find_color(skill_color_50, box=self.click_box) or \
            biz_auto().find_color(skill_color_50_v2, box=self.click_box)


class SkillAttack(SkillCommon):
    def click(self, times=1, sleep_ms=100):
        point = self.click_box.get_rand_point()
        t = 1.5 * random.uniform(0.8, 1.2)
        biz_auto().left_click(point.x, point.y, press_sec=t)

    def left_down(self):
        point = self.click_box.get_rand_point()
        biz_auto().left_down(point.x, point.y)

    def left_up(self):
        point = self.click_box.get_rand_point()
        biz_auto().left_up(point.x, point.y)


class SkillJumpBack(SkillCommon):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.quick_flash_use_times = []

    def can_quick_flash(self, time_limit=0):
        if len(self.quick_flash_use_times) == 0:
            return True

        now = time.time()
        # 指定了N秒内只能使用一次
        if time_limit > 0 and now - self.quick_flash_use_times[-1] <= time_limit:
            return False

        if len(self.quick_flash_use_times) <= 1:
            return True

        # 连闪不可用的条件是最近30秒内使用了两次
        if now - self.quick_flash_use_times[-1] < 15 and now - self.quick_flash_use_times[-2] < 30:
            return False
        return True

    def quick_flash(self, direction=0):
        # dir: 0-右,1-下,2-左,3-上 (顺时针)
        start_point = self.click_box.get_rand_point()
        dis = 50 * random.uniform(0.9, 1.1)
        end_point = start_point.gen_point(dis, 0)
        if direction == 1:
            end_point = start_point.gen_point(0, dis)
        elif direction == 2:
            end_point = start_point.gen_point(-dis, 0)
        elif direction == 3:
            end_point = start_point.gen_point(0, -dis)
        biz_auto().mouse_move(start_point.x, start_point.y, end_point.x, end_point.y, steps=5,
                              base_delay=0.001)
        self.quick_flash_use_times.append(time.time())
        self.quick_flash_use_times = self.quick_flash_use_times[:20]
        time.sleep(0.2)

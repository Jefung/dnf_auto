import math
import os
import sys
import time

from auto_easy import Timeout
from auto_easy.global_log import logger
from auto_easy.models import Point, YoloItem, cvt_items2points
from auto_easy.models.ctx import DepInfo, Ctx
from biz.constant import DNFCC
from biz.dal.button import get_status_running, block_with_status
from biz.det_ai.detect import get_ai_result, loop_get_ai_result
from biz.det_ai.role import get_role
from biz.det_pic import XZDXC_DHXBX5, XZDXC_JZADGD1, WT_HSDD, ST_TSZFHAN
from biz.models import AIItemBoss, YoloItemMonster, YoloItemRole, YoloItemGuidePost
from biz.models import ItemT
from biz.models.battle_his import conf_dir, HisBattleRecord, get_battle_his
from biz.models.ctx_dnf import DNFCtx
from biz.move.move_random import move_random
from biz.move.wheel import auto_change_wheel_status, get_wheel
from biz.scenes import ExecutorDep
from biz.skill.skill_mgr import get_skill_mgr
from biz.win_core import biz_auto

battle_his_path = os.path.join(conf_dir, 'battle_his_records.pickle')


# logger.debug(f'历史战斗信息: {battle_his_path}')
class ExecBattleMonsterBase(ExecutorDep):
    def __init__(self):
        super().__init__("打怪")

    @property
    def dep_info(self):
        return DepInfo(ai_includes=[ItemT.Role, ItemT.Monster], ai_excludes=[ItemT.GuidePost])

    def _exec_optional(self, ctx: DNFCtx) -> bool:
        self.battle_init(ctx)

        battle_to = Timeout(30)
        while battle_to.not_timeout():
            if not get_status_running():
                get_wheel().stop_move()
                block_with_status()
                logger.debug("[寻路] ################ 暂停后重新开始移动 #####################")
            # 循环条件判断
            # 检测到路标直接退出
            ai_det = get_ai_result()
            if ai_det.check(include=[YoloItemGuidePost]):
                break

            # 检测怪物和人物
            ai_det = loop_get_ai_result(include=[YoloItemMonster, YoloItemRole])
            if not ai_det.check(include=[YoloItemMonster, YoloItemRole]):
                break
            # 前置校验: 没通过则继续循环
            if not self.battle_prepare(ctx):
                continue

            # 靠近怪物
            if not self.move_to_monster(ctx):
                continue

            # 释放技能
            if not self.release_skill(ctx):
                continue

            logger.info("完成一次battle（移动+连续打怪）")
            if biz_auto().find_pics(ST_TSZFHAN).is_detected:
                break
            # TODO: 待验证是否需要增加距离

        if battle_to.is_timeout():
            logger.error("战斗超时（{}s）, 随机移动".format(battle_to.seconds))
            move_random()

        used_skills = get_skill_mgr(ctx).cur_room_used_skill.get_all(desc=True)
        used_skills_name = [skill.name for skill in used_skills]

        if used_skills_name:
            rec = HisBattleRecord(
                role_id=ctx.role_info.id,
                dxc_name=ctx.dxc_info.name,
                dxc_battle_id=ctx.battle_info.battle_id,
                room_number=ctx.battle_info.room_number,
                skills_name=used_skills_name
            )
            get_battle_his(ctx).insert(rec)

        # todo: 暂时只在西部图生效
        if ctx.dxc_info.name == XZDXC_DHXBX5:
            get_battle_his(ctx).save(battle_his_path)
        return True

    def battle_init(self, ctx: DNFCtx):
        # 重置状态
        get_skill_mgr(ctx).release_buff()
        get_skill_mgr(ctx).reset_room()

    # 打怪前置校验: 判断场景做特定化操作
    def battle_prepare(self, ctx: Ctx):
        return True
        pass

    # 移动到怪物: 选择怪物,计算距离,位移
    @auto_change_wheel_status
    def move_to_monster(self, ctx: DNFCtx):
        prev_dis = sys.maxsize

        move_to = Timeout(8)
        while move_to.not_timeout():
            if not get_status_running():
                get_wheel().stop_move()
                block_with_status()
                logger.debug("[近怪] ################ 暂停后重新开始移动 #####################")
            # logger.debug('循环近怪')
            to = Timeout(0.1)

            dis_to = Timeout(0.5)
            while dis_to.not_timeout():
                det = loop_get_ai_result(include=[YoloItemMonster, YoloItemRole], to_sec=0.5)
                if not det.check(include=[YoloItemMonster, YoloItemRole]):
                    logger.info("[近怪] 寻怪过程中未找到怪物/人物, 默认两者覆盖")
                    return False

                    # 计算人物应该移动的距离
                role = get_role(det)
                monsters = det.get_items_by_cls(YoloItemMonster)
                closest_monster = role.cal_closest(monsters)
                both_dis = self.get_distance(ctx)
                wall_width = ctx.battle_info.wall_width

                target_point = cal_target_with_monsters(role, monsters, both_dis, wall_width)
                dis = target_point.get_distance(role.middle_point)
                if dis < prev_dis:
                    break
                time.sleep(0.1)
                logger.debug(f'持续寻找最短路径, cur_dis({dis}), prev_dis({prev_dis})')

            if dis > 50 and abs(dis - prev_dis) <= 20:
                logger.debug(f'距离变化太小, 人物不移动, 可能按移动按钮未成功，cur_dis({dis}), prev_dis({prev_dis})')
                get_wheel().stop_move()

            prev_dis = dis
            # logger.debug(f'role: {role.middle_point}, monster: {points_2_str(cvt_items2points(monsters))},'
            #              f' monster_kf: {points_2_str(cvt_items2points(monsters))} target_point: {target_point}')

            # 检测是否在目标点附近
            if role.middle_point.is_nearby(target_point, x_radius=40, y_radius=30):
                logger.info("[近怪] 已在怪物目标点附近")
                return True

            # todo: 不一定移动到固定的点,可以尝试上下左右移动
            predict_cost = get_wheel().move_start2end(role.middle_point, target_point, False)
            logger.debug(
                "[近怪] 找到怪物并移动, 预计耗时: {:.3f}, 人物({}), 目标({};差距<{},{}>), 最近的怪物({}, 距离{})".format(
                    predict_cost,
                    role.middle_point,
                    target_point,
                    target_point.x - role.middle_point.x,
                    target_point.y - role.middle_point.y,
                    closest_monster.middle_point,
                    role.middle_point.get_distance(closest_monster.middle_point),
                ))
            if predict_cost < 0.2:
                logger.debug("[近怪] 直接完成位移")
                time.sleep(predict_cost)
                # get_wheel().stop_move()
                return True

            while to.not_timeout():
                # logger.debug('sleep')
                time.sleep(0.01)

        if move_to.is_timeout():
            get_wheel().stop_move()
            logger.error('[近怪] 移动超时')
        return False

    # 获取人物和怪物的距离
    # TODO: 固定先写死,后续可以根据角色来动态设定
    def get_distance(self, ctx: DNFCtx):
        if ctx.role_info.cc is not None:
            if ctx.role_info.cc == DNFCC.GMGSZ:
                return 200

        return 100

    # 释放技能
    def release_skill(self, ctx: DNFCtx):
        skill_mgr = get_skill_mgr(ctx)
        # logger.debug('释放技能')
        to_use = get_battle_his(ctx).get_optimal_skills_name(ctx.role_info.id, ctx.dxc_info.name,
                                                             ctx.battle_info.room_number)
        not_use = get_battle_his(ctx).get_optimal_skills_name(ctx.role_info.id, ctx.dxc_info.name,
                                                              ctx.battle_info.room_number + 1)
        logger.debug(f'room_id: {ctx.battle_info.room_number}, to_use: {to_use}, not_use: {not_use}')

        ai_det = loop_get_ai_result(include=[YoloItemMonster, YoloItemRole], to_sec=0.5)
        if not ai_det.check(include=[YoloItemMonster, YoloItemRole]):
            logger.info(f"[战斗] 未找到怪物或人物, 退出")
            return False
        prev_role = get_role(ai_det)
        to = Timeout(20)
        while to.not_timeout():
            if block_with_status():
                logger.debug("[战斗] ################ 暂停后重新开始移动 #####################")

            if biz_auto().find_pics(ST_TSZFHAN).is_detected:
                break

            # 检测到路标直接退出
            ai_det = get_ai_result()
            if ai_det.check(include=[YoloItemGuidePost]):
                break

            ai_det = loop_get_ai_result(include=[YoloItemMonster, YoloItemRole], to_sec=0.2)
            if ai_det.check(include=[YoloItemRole], exclude=[YoloItemMonster]):
                logger.info(f"[战斗] 只有人物没有怪物, 认为成功退出")
                return True

            if not ai_det.check(include=[YoloItemMonster]):
                logger.info(f"[战斗] 未找到怪物, 退出")
                return False

            if ai_det.check(include=[YoloItemRole]):
                role = get_role(ai_det)
                # TODO: debug代码
                if not role:
                    logger.error('role is None, ai_result={}'.format(ai_det))
                prev_role = role
            else:
                logger.debug('只有怪物没有人物,复用历史人物信息')
                role = prev_role

            # TODO: debug代码
            if role is None:
                logger.error('role is None, ai_result={}, prev: {}'.format(ai_det, prev_role))

            monsters = ai_det.get_items_by_cls(YoloItemMonster)

            closest_monster = role.cal_closest(monsters)
            boss = ai_det.get_item_by_cls(AIItemBoss)
            if boss is not None:
                logger.debug(f'[战斗] 怪物列表中包含领主,优先打领主, {boss}')
                closest_monster = boss
            logger.debug(f'[战斗] 计算人物和怪物距离, 人物({role.middle_point}), 怪物({closest_monster.middle_point}),'
                         f'x轴距离({role.middle_point.x - closest_monster.middle_point.x}),'
                         f'y轴距离({role.middle_point.y - closest_monster.middle_point.y})')

            if abs(role.middle_point.x - closest_monster.middle_point.x) > 200:
                logger.info('[战斗] 人物和目标怪物在X轴过远, 退出打怪')
                return False

            # TODO: Y轴小位移,后续可以尝试下
            if abs(role.middle_point.y - closest_monster.middle_point.y) > 40:
                logger.info('[战斗] 人物和目标怪物在Y轴过远, 退出打怪')
                return False

            get_wheel().adjust_forward(role.middle_point, closest_monster.middle_point)

            if abs(role.middle_point.x - closest_monster.middle_point.x) < 25:
                logger.info('[战斗] 人物和目标怪物过近, 后跳一下')
                skill_mgr.jump_back()
                time.sleep(0.1)

            logger.info('[战斗] 怪物在人物附近,释放技能')
            for _ in range(2):
                # 有领主且没释放过觉醒,优先释放觉醒
                skill_50_usable = skill_mgr.skill_50.is_usable()
                can_use_50 = True
                if ctx.dxc_info.dxc_sub_map == XZDXC_JZADGD1 and ctx.battle_info.room_number <= 3:
                    can_use_50 = False
                if ctx.dxc_info.dxc_sub_map == WT_HSDD and ctx.battle_info.room_number <= 7:
                    can_use_50 = False
                if skill_mgr.skill_50.click_times > 1:
                    can_use_50 = False

                if closest_monster.is_class(AIItemBoss) and skill_50_usable and can_use_50:
                    # if loop_until_true(skill_mgr.skill_50.is_usable, to_ms=1000):
                    logger.info('[战斗] 对领主释放觉醒')
                    skill_mgr.release_skill_50()
                else:

                    logger.debug('[战斗] 开始释放技能')
                    skill_mgr.release_common_skill(to_use, not_use)
                    logger.debug('[战斗] 结束释放技能')

                ai_det = loop_get_ai_result(include=[YoloItemMonster], to_sec=0.5)
                logger.debug(f'[战斗] 检测结果：{ai_det}')

                # if ai_det.check()
                if len(ai_det.get_items_by_cls(YoloItemGuidePost)) >= 3:
                    logger.info('[战斗] 检测到路标, 退出打怪')
                    break

                if ai_det.check(exclude=[YoloItemMonster], include=[YoloItemGuidePost]):
                    logger.debug('[战斗] 不存在怪物但存在移动标识, 跳出打怪')
                    break
                logger.debug('[战斗] 检测不到怪物和移动标识, 怪物未死,再次释放技能')

            time.sleep(0.001)
        if to.is_timeout():
            logger.error('[战斗] 释放技能超时, to: {}s, 随机移动'.format(to.seconds))
            move_random()


def get_left_right_end_point(points: list[Point]) -> (Point, Point):
    leftmost_point = points[0]
    rightmost_point = points[0]

    for point in points[1:]:
        if point.x < leftmost_point.x:
            leftmost_point = point
        if point.x > rightmost_point.x:
            rightmost_point = point
    return leftmost_point, rightmost_point


def cal_target_with_monsters(role: YoloItem, monsters: list[YoloItem], both_distance=100, wall_width=100):
    # 先判断在最左边还是在最右边
    points = cvt_items2points(monsters)

    leftmost_point, rightmost_point = get_left_right_end_point(points)
    left = True
    while True:
        if role.middle_point.on_other_left(leftmost_point):
            break
        if role.middle_point.on_other_right(rightmost_point):
            left = False
            break

        # 不在左边，也不在右边，计算靠哪边近
        if abs(role.middle_point.x - leftmost_point.x) < abs(role.middle_point.x - rightmost_point.x):
            left = True
        else:
            left = False
        break

    # 找出最左边或者最右边附近的点，并计算出中心点
    target_point = leftmost_point if left else rightmost_point

    # 考虑到可能怪物扎堆,分布在Y轴上,这里取先取附近的点,然后找出这些点的中心点
    distance_threshold = 30
    nearby_points = [point for point in points if abs(point.x - target_point.x) <= distance_threshold]
    target_point = find_closest_to_center(nearby_points)

    # 如果有领主,优先选择领主
    for monster in monsters:
        if monster.is_class(AIItemBoss):
            target_point = monster.middle_point
            # logger.debug('[计算] 优先选择领主')
            break

    # 上面发现了目标怪物，这里移动DISTANCE距离，作为打怪距离
    if left:
        target_point.move_x(-both_distance, min_x=10)
    else:
        target_point.move_x(both_distance, max_x=biz_auto().width - 10)

    # 位置糾偏，如果要走的位置在墻體里，則改到另外一個方向
    if target_point.x <= wall_width:
        logger.info("[计算] 位置糾偏(左糾偏到右)")
        target_point.move_x(both_distance * 2, max_x=biz_auto().width - 10)
    if target_point.x >= biz_auto().width - wall_width:
        logger.info("[计算] 位置糾偏(右糾偏到左)")
        target_point.move_x(-both_distance * 2, min_x=10)

    return target_point


def find_closest_to_center(points):
    # 计算质心 (center)
    center_x = sum(p.x for p in points) / len(points)
    center_y = sum(p.y for p in points) / len(points)

    # 找到离质心最近的点
    closest_point = None
    min_distance = float('inf')  # 初始设置为无穷大

    for p in points:
        # 计算点 p 到质心的距离
        distance = math.sqrt((p.x - center_x) ** 2 + (p.y - center_y) ** 2)

        # 更新最小距离和最近点
        if distance < min_distance:
            min_distance = distance
            closest_point = p

    return closest_point


if __name__ == "__main__":
    # name(怪物-fydsyc)-type(怪物)-class(AIItemMonster)-mid_point(<744,246>)

    ExecBattleMonsterBase().run(Ctx())

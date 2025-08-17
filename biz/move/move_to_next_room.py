import copy
import time
from typing import List

from auto_easy import YoloItem, cvt_items2points, cnt_point, ItemT, loop_with_sleep, Timeout, Circle, \
    MYoloItem
from auto_easy.global_log import logger
from auto_easy.models.ctx import Ctx
from auto_easy.utils.cls_util import is_class_name
from biz.constant import JOB_HSDD
from biz.dal.button import block_with_status, get_status_running
from biz.det_ai.detect import get_ai_result, loop_get_ai_result
from biz.det_ai.role import get_role
from biz.det_pic import ST_STZSZAN, XZDXC_DHXBX5, WT_NSHY
from biz.models import YoloItemRole, AIItemGuidePostSanjiao, AIItemGuidePostYD, AIItemGuidePostDSJ, YoloItemGuidePost, \
    YoloItemBuildingMZ, AIItemGuideFinal, AIItemGuidePostCircle, AIItemGuideSpecial, AIItemGuidePostLZ
from biz.models.ctx_dnf import DNFCtx
from biz.move.move_random import move_random
from biz.move.wheel import get_wheel, auto_change_wheel_status
from biz.skill.skill_mgr import get_skill_mgr
from biz.win_core import biz_auto, init_auto_core


@auto_change_wheel_status
def move_to_next_room(ctx: DNFCtx = None):
    if not get_status_running():
        get_wheel().stop_move()
        block_with_status()
        logger.debug("[寻路] ################ 暂停后重新开始移动 #####################")

    if ctx is None:
        ctx = DNFCtx()

    ai_res = get_ai_result()
    if not ai_res.exists_types([ItemT.GuidePost, ItemT.Role]):
        return False

    role = get_role(ai_res)
    gps = ai_res.get_items_by_type(ItemT.GuidePost)
    if len(gps) == 1:
        forward_right = gps[0].middle_point.x > role.middle_point.x
    else:
        # logger.debug(gps[0].middle_point)
        points = cvt_items2points(gps)
        # logger.debug(points[0].x)
        # logger.debug(points)
        right_point_cnt = cnt_point(points, lambda x: x.x > role.middle_point.x)
        forward_right = right_point_cnt >= (len(gps) - right_point_cnt)  # 倾向于右边, 右边点数量 >= 左边点数量

    # logger.debug("[寻路] 路标方向向右({}); 初始化".format(forward_right))

    # TODO: 增加超时&随机移动，避免来回移动，卡死
    to = Timeout(ctx.battle_info.move_to_sec)
    loop_times = 0
    while to.not_timeout():
        if not get_status_running():
            get_wheel().stop_move()
            block_with_status()
            logger.debug("[寻路] ################ 暂停后重新开始移动 #####################")

        loop_times += 1
        # logger.info("[寻路] 循环移动, 累计次数: {}".format(loop_times))

        if not biz_auto().find_pics(ST_STZSZAN).is_detected:
            logger.info('[寻路] 黑屏, 移动结束')
            break

        # 移动坐标会闪烁，可能会识别不到，这里额外识别一次
        ai_res = loop_get_ai_result([ItemT.GuidePost])
        if not ai_res.exists_type(ItemT.GuidePost):
            logger.info("[寻路] 未找到路标")
            break

        gps = ai_res.get_items_by_type(ItemT.GuidePost)

        # 优化点: 有坐标，没人物，复用之前的人物坐标
        if ai_res.exists_type(ItemT.Role):
            role = get_role(ai_res)
        else:
            logger.info("[寻路] 未识别到人物, 复用之前的人物坐标")

        # 夺回西部线第二房间优化
        if proc_custom_move_with_cache(ctx, ai_res):
            logger.info("[寻路] 命中自定义策略")
            continue
        # 优化点：优先移动Y轴
        mz_list = ai_res.get_items_by_cls(YoloItemBuildingMZ)
        target_gp = get_target_guidepost(role, gps, mz_list=mz_list, forward_right=forward_right)
        target_mp = target_gp.middle_point

        # logger.debug('{},{}'.format(target_gp.in_classes([AIItemGuideSpecial]), ctx.battle_info.name))
        if target_gp.in_classes([AIItemGuideSpecial]) and ctx.battle_info.name == JOB_HSDD:
            logger.debug(f'黑色大地特殊门，坐标y轴设置为最大，原坐标：{target_gp.middle_point}')
            target_mp.move_y(500, max_y=biz_auto().screen_box.height)

        logger.debug('target_gp: {}, target_mp: {}'.format(target_gp, target_mp))
        predict_cost = get_wheel().move_start2end(role.middle_point, target_mp)
        logger.info("[寻路] 沿路标({})移动, 预期耗时{:.3f}秒".format(target_gp.name, predict_cost))

        # 如果选择移动到最远的路标,且x距离大于300,尝试进行闪现
        # if abs(role.middle_point.x - target_gp.middle_point.x) > 300:
        #     # TODO: 暂时不使用快闪, 有的角色没有配置
        #     if False and attempt_use_quick_flash(ctx, role, gps):
        #         predict_cost = get_wheel().move_start2end(role.middle_point, target_gp.middle_point)
        #         continue

        final_cls_list = [AIItemGuidePostLZ, AIItemGuideSpecial]
        route_final = target_gp.in_classes(final_cls_list)

        if route_final:
            to1 = Timeout(predict_cost)

            logger.info(f"[寻路] 路由到最终路标, 超时时间设置为 {(to1.seconds):.3f}s, 位置: {target_gp.middle_point}")
            flag = True
            while to1.not_timeout():
                ai_res = loop_get_ai_result(final_cls_list, to_sec=0.8)
                # 退出条件: 有最终路标 -> 无最终路标 -> 有最终路标
                if not ai_res.exists_cls_list(final_cls_list, min_num=1):
                    flag = False
                elif not flag:
                    logger.debug("[寻路] 最终路标刷新(有->无->有), 重新触发路由")
                    break
                time.sleep(0.1)
        else:
            logger.info("[寻路] 路由到非最终路标, sleep 0.1秒")
            to2 = Timeout(0.1)
            # 检测到最终路标, 直接跳出
            while to2.not_timeout():
                ai_res = get_ai_result()
                if ai_res.exists_cls_list(final_cls_list, min_num=1):
                    # logger.debug("[寻路] 最终路标刷新(无->有), 重新触发路由")
                    break
                time.sleep(0.05)

    if to.is_timeout():
        logger.info("[寻路] 移动超时, 可能存在循环移动，进行随机移动后退出")
        get_skill_mgr(ctx).release_attack()
        move_random()
        return False


prev_ts = -1


def proc_custom_move_with_cache(ctx: Ctx, ai_res: MYoloItem):
    global prev_ts
    if time.time() - prev_ts < 60:
        logger.debug('5秒内不再调用')
        return False

    if proc_custom_move(ctx, ai_res):
        prev_ts = time.time()
        return True


def proc_custom_move(ctx: DNFCtx, ai_res: MYoloItem):
    if proc_custom_move_hsny(ctx, ai_res):
        return True
    # TODO: 改为判断具体地下城的图;支持可扩展
    hit = ctx.dxc_info.name == XZDXC_DHXBX5 and ctx.battle_info.room_number == 2
    # if ctx.dxc_info.room_number == 2:
    #     logger.debug(f'proc_custom_move {ctx.job_info.name} and {ctx.dxc_info.room_number}: {hit}')
    if not hit:
        return False

    if not ai_res.exists_type(ItemT.Role):
        logger.debug('无人物')
        return False
    role = get_role(ai_res)

    if not ai_res.exists_cls_list([AIItemGuidePostYD, AIItemGuidePostDSJ], min_num=1):
        logger.debug('无终点坐标')
        return False
    final_item = ai_res.get_item_by_cls_list([AIItemGuidePostDSJ, AIItemGuidePostYD])

    if role.middle_point.x >= final_item.middle_point.x:
        logger.debug('人物在终点的右边')
        return False

    # 第二个点: 人物向上移动(可选)
    point2 = role.middle_point
    tmp_y = 300
    if point2.y < tmp_y:  # 人物在Y轴350下面
        return False
    logger.debug("[寻路] 命中自定义策略, 向上移动")
    dis = (200 + point2.y - tmp_y)
    logger.debug(dis)
    point2.y -= dis
    cost = get_wheel().move_start2end(role.middle_point, point2)
    time.sleep(cost)
    return True


def proc_custom_move_hsny(ctx: DNFCtx, ai_res: MYoloItem):
    hit = ctx.battle_info.room_number == 1 and ctx.dxc_info.name == WT_NSHY
    if not hit:
        return False
    if not ai_res.check(include=[AIItemGuidePostCircle, YoloItemRole]):
        return False

    logger.debug('哈斯纳伊第一张图靠左边走')
    to = Timeout(10)
    i = 0
    while to.not_timeout():
        i += 1
        ai_res = get_ai_result()
        if not ai_res.check(include=[AIItemGuidePostCircle, YoloItemRole]):
            logger.debug('未找到人物和开门机关,退出自定义策略')
            return i >= 2
        role = get_role(ai_res)
        gps = ai_res.get_items_by_cls(AIItemGuidePostCircle)
        left_gp = min(gps, key=lambda g: g.middle_point.x)
        cost = get_wheel().move_start2end(role.middle_point, left_gp.middle_point)
        time.sleep(min(cost, 0.2))
    return False


def attempt_use_quick_flash(ctx: DNFCtx, role: YoloItemRole, gps: List[YoloItemGuidePost]) -> bool:
    # 删除'移动'和'大三角'路标,因为部分场景其是作为方向提示,而不是指向具体的门
    filtered_gps = [gp for gp in gps if not gp.is_class(AIItemGuideFinal)]
    if len(filtered_gps) < 3:
        return False
    y_list = [gp.middle_point.y for gp in filtered_gps + [role]]
    if max(y_list) - min(y_list) > 25:
        return False
    farthest = role.cal_farthest(gps)

    if abs(role.middle_point.x - farthest.middle_point.x) < 350:
        return False

    direction = 0 if role.middle_point.x < farthest.middle_point.x else 2
    if not get_skill_mgr(ctx).use_quick_flash(direction, time_limit=20):
        return False
    logger.info("[寻路] 水平线移动,且距离大于350,使用快闪加速,role({})".format(role.middle_point))
    return True


def get_target_guidepost(role: YoloItemRole, gps: List[YoloItemGuidePost], mz_list: List[YoloItemBuildingMZ] = None,
                         forward_right=None) -> YoloItem:
    gps = sorted(gps, key=lambda item: role.middle_point.get_distance(item.middle_point))

    # 剔除距离人物过近的坐标,不然会导致人物移动异常(角度过大),比如<471,354>到<472,350>
    filtered_gps = [gp for gp in gps if gp.middle_point.get_distance(role.middle_point) > 10]
    if len(filtered_gps) > 0 and len(filtered_gps) != len(gps):
        logger.info(f'[寻路] 剔除距离人物过近的坐标, 数量从{len(gps)}->{len(filtered_gps)}')
        gps = filtered_gps

    # 如果存在特殊的路标，直接移动，比如黑色大地中途出现的新门
    for gp in gps:
        if gp.is_class(AIItemGuideSpecial):
            logger.info(f'[寻路] 存在特殊路标, 移动到{gp.name}')
            return gp

    # logger.debug("{};{};{}".format(role.middle_point, points_2_str(cvt_items2points(gps)),forward_right))
    # 优化：如果同时存在'移动文字'和'大三角', 只保留'大三角'(指向更准)
    idx_yd = -1
    idx_dsj = -1
    for idx, gp in enumerate(gps):
        if gp.is_class(AIItemGuidePostYD):
            idx_yd = idx
        if gp.is_class(AIItemGuidePostDSJ):
            idx_dsj = idx
    if idx_yd >= 0 and idx_dsj >= 0:
        del gps[idx_yd]

    # 优化：如果有'移动文字'和'大三角'，直接移动
    for gp in gps:
        if gp.is_class(AIItemGuidePostYD) or gp.is_class(AIItemGuidePostDSJ):
            logger.info(f'[寻路] 直接选择移动文字or大三角, 移动到{gp.name}')
            return gp

    target = role.cal_farthest(gps)
    need_farthest = True

    # 位移过程中有门柱, 先位移到距离门柱最近的点
    # 先找出在移动路线附近的门柱,且该门柱不再终点附近(可能是入口本身的门柱)
    mid_mz_points = []
    for mz in mz_list:
        cc = Circle('', mz.middle_point, 90)
        # 判断门柱是否在移动路径上
        if not cc.in_hr_line(role.middle_point, target.middle_point):
            continue
        # 判断门柱是不是在终点附近(可能是入口本身的门柱)
        if cc.contain_point(target.middle_point):
            continue
        mid_mz_points.append(mz.middle_point)

    if mid_mz_points and len(gps) > 1:
        # 按距离人物从近到远排序
        mid_mz_points = sorted(mid_mz_points, key=lambda point: role.middle_point.get_distance(point))
        closest_mz_point = mid_mz_points[0]
        closest_gp = gps[0]
        # 异常情况: 最近的坐标在人物和门柱直接,按坐标移动会移动到门柱侧
        if is_point_inside_rectangle(role.middle_point, closest_gp.middle_point, closest_mz_point):
            # logger.info('[寻路] 移动过程中有门柱, 且最近的点在人物和门柱之间, 剔除该点, 人物({}),近点({}), 门柱({})'.format(
            #     role.middle_point, closest_gp.middle_point, closest_mz_point))
            gps = gps[1:]

        need_farthest = False
        prev_target = target
        target = role.cal_closest(gps)
        # logger.info('[寻路] 移动过程中有门柱, 选择最近的点({})位移, 人物({}), 原本终点({}), 门柱({})'.format(
        #     target.middle_point, role.middle_point, prev_target.middle_point, cc.point))

    if forward_right is None:
        logger.info("[寻路] 无指定方向，选择移动到最{}的路标".format('远' if need_farthest else '近'))
        return target

    # 异常case1：人物在持续移动，识别出人物左右都有路标的情况
    left_items = role.cal_left(gps)
    right_items = role.cal_right(gps)
    if len(left_items) > 0 and len(right_items) > 0:
        target_items = right_items if forward_right else left_items
        if need_farthest:
            target = role.cal_farthest(target_items)
        else:
            target = role.cal_closest(target_items)
        logger.info("[寻路] 人物左右两边均有路标，根据方向选择，forward_right({})".format(forward_right))
        return target

    # 异常case：人物在持续向右移动，但只识别出左边的小三角路标，右边的文字路标未识别出来
    if len(gps) == 1 and is_class_name(gps[0], AIItemGuidePostSanjiao):
        new_target = copy.deepcopy(gps[0])

        if new_target.middle_point.y >= biz_auto().screen_box.height * (4 / 5):
            logger.info("[寻路] 人物移动中只有一个三角路标，且向下，直接选择")
            return new_target

        if forward_right and new_target.middle_point.x <= role.middle_point.x:
            new_target.move(role.middle_point.x - new_target.middle_point.x + 30, 0)
        if not forward_right and new_target.middle_point.x >= role.middle_point.x:
            new_target.move(role.middle_point.x - new_target.middle_point.x - 30, 0)
        logger.info(
            "[寻路] 人物移动中只有一个三角路标，没有文字路标，根据方向选择，forward_right({})".format(forward_right))
        return new_target

    # logger.info("[寻路] 选择距离最{}的路标".format('远' if need_farthest else '近'))
    return target


# 判断 B是不是在A和C构建的长方形里面, 不是则返回False
def is_point_inside_rectangle(point_a, point_b, point_c):
    min_x = min(point_a.x, point_c.x)
    max_x = max(point_a.x, point_c.x)
    min_y = min(point_a.y, point_c.y)
    max_y = max(point_a.y, point_c.y)

    return min_x <= point_b.x <= max_x and min_y <= point_b.y <= max_y


if __name__ == '__main__':
    init_auto_core(1)
    loop_with_sleep(100, 2, move_to_next_room, logger)

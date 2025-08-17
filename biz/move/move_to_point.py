import time

from auto_easy.utils import logger
from biz.det_ai.detect import get_ai_result
from biz.models import Point, ItemT
from biz.move.wheel import get_wheel, auto_change_wheel_status


@auto_change_wheel_status
def move_to_point_continue(target):
    ts_start = time.time()
    timeout = 5
    role = get_ai_result().get_item_by_type(ItemT.Role)
    while True:
        if role is None:
            logger.info("未检测到人物，退出")
            return True
        if role.middle_point.is_nearby(target, 20, 20):
            logger.info("移动到指定目标{},退出移动".format(target))
            return True
        if time.time() - ts_start > timeout:
            logger.error("移动超过{}秒,退出移动".format(timeout))
            return False
        get_wheel().move_start2end(role.middle_point, Point(78, 281))
        time.sleep(0.1)
        role = get_ai_result().get_item_by_type(ItemT.Role)


if __name__ == '__main__':
    target = Point(78, 281)
    while True:
        print("--------------------")
        try:
            move_to_point_continue(target)
        except:
            pass
        time.sleep(5)

        # role = get_ai_result().get_items_by_type(ItemType.Role)[0]
        # while not role.middle_point.is_nearby(target, 20,20):
        #     get_wheel().move_start2end(role.middle_point, Point(78,281))
        #     time.sleep(0.1)
        #     role = get_ai_result().get_items_by_type(ItemType.Role)[0]
        # get_wheel().stop_move()

    # while True:
    #
    #     y = 305
    #     end = Point(80,y)
    #     role = get_ai_result().get_items_by_type(ItemType.Role)[0]
    #     while not ( y-10 < role.middle_point.y < y+10):
    #         if role.middle_point.y > y:
    #             target = Point(role.middle_point.x, 0)
    #         else:
    #             target = Point(role.middle_point.x, get_dm_mgr().window_height)
    #         cost = get_wheel().move_start2end(role.middle_point, target, wait=False)
    #         time.sleep(min(cost, 0.02))
    #         role = get_ai_result().get_items_by_type(ItemType.Role)[0]
    #         print(role.middle_point)
    #
    #     y = 365
    #     end = Point(74,y)
    #     role = get_ai_result().get_items_by_type(ItemType.Role)[0]
    #     while not ( y-10 < role.middle_point.y < y+10):
    #         if role.middle_point.y > y:
    #             target = Point(role.middle_point.x, 0)
    #         else:
    #             target = Point(role.middle_point.x, get_dm_mgr().window_height)
    #         cost = get_wheel().move_start2end(role.middle_point, target, wait=False)
    #         time.sleep(min(cost, 0.02))
    #         role = get_ai_result().get_items_by_type(ItemType.Role)[0]
    #         print(role.middle_point)
    #
    #     get_wheel().stop_move()
    #     break

    # print(role)
    # move_to_point(role.middle_point, end)
    # time.sleep(1)
    # print("---------------------")

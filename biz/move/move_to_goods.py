from biz.move.wheel import auto_change_wheel_status


@auto_change_wheel_status
def move_to_goods():
    # 优化：捡完物品后如果有路标，则直接移动到下一个房间
    # # TODO：部分场景需要定向走向其他的图
    # if ai_result.exists_type(ItemT.GuidePost):
    #     return move_to_next_room()

    return True


if __name__ == '__main__':
    move_to_goods()
    # while True:
    #     time.sleep(1)
    #     print("####### 开始循环[找怪 -> 打怪 -> 过图] ###############")
    #     try:
    #         battle()
    #         move_to_next_room()
    #
    #     exception Exception as e:
    #         print("捕获异常￥￥￥￥￥￥￥￥￥")
    #         print(e)

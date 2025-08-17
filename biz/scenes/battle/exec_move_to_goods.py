import time

from auto_easy import logger, Timeout
from auto_easy.dag.executor import ExecutorPicClick, ExecutorTryPicClick
from auto_easy.models.ctx import DepInfo, Ctx
from biz.constant import JOB_HSDD
from biz.det_ai.detect import get_ai_result
from biz.det_ai.goods import get_good_item
from biz.det_ai.role import get_role
from biz.det_pic import ST_JWPAN, ST_FHCZ
from biz.models import ItemT, YoloItemBuildingMZ, AIItemGuideSpecial
from biz.models.ctx_dnf import DNFCtx
from biz.move.move_random import move_up, move_random
from biz.move.wheel import get_wheel
from biz.scenes import ExecutorDep
from biz.skill.skill_mgr import get_skill_mgr


class ExecMove2Goods(ExecutorDep):
    def __init__(self):
        super().__init__("捡东西")

    @property
    def dep_info(self):
        return DepInfo(
            ai_includes=[ItemT.Goods],
            ai_excludes=[ItemT.Monster]
        )

    def _hit_optional(self, ctx: DNFCtx) -> bool:
        if not ctx.battle_info.need_get_good:
            logger.debug('ctx参数设置不需要捡物品，跳过')
            return False
        return super()._hit_optional(ctx)
        # return get_ai_result().exists_type(ItemT.Goods)

    # @auto_change_wheel_status
    def _exec_optional(self, ctx: DNFCtx) -> bool:
        # TODO: 按Executor设计优化
        to = Timeout(10)
        retry_time = 2
        while to.not_timeout():

            exec = ExecutorPicClick(ST_JWPAN, det_to=0.2)
            if exec.hit(ctx):
                get_wheel().stop_move()
                ok = exec.run(ctx)
                logger.debug('手动捡物品： {}'.format(ok))

            ai_result = get_ai_result()
            if not ai_result.exists_type(ItemT.Role) and retry_time < 1:
                logger.info("[捡物] 有物品，无人物，尝试小步随机移动")
                if retry_time == 0:
                    move_up()
                else:
                    move_random()
                retry_time += 1
                continue

            if not ai_result.exists_type(ItemT.Goods):
                logger.info("[捡物] 无物品，返回")
                break

            goods = get_good_item(ai_result)
            # 剔除距离门柱过近的物品
            mz_list = ai_result.get_items_by_cls(YoloItemBuildingMZ)
            if mz_list:
                for good in goods:
                    for mz in mz_list:
                        if good.middle_point.get_distance(mz.middle_point) < 80:
                            goods.remove(good)
                            logger.debug(f'[捡物] 物品({good.middle_point})距离门柱({mz.middle_point})过近, 剔除')
                            break
            if len(goods) == 0:
                logger.info("[捡物] 无物品，返回")
                break

            # todo: 之前会采纳历史人物信息,这里暂时取消,后续观测有问题再补充
            role = get_role(ai_result)
            # role = get_role_with_his(ai_result, 300)
            if role is None:
                logger.info("[捡物] 无人物，返回")
                return False

            # 取距离最近的物品
            closest_goods = role.cal_closest(goods)

            # 特殊情况，左右都有物品，取右边最近的物品
            left_goods = role.cal_left(goods)
            right_goods = role.cal_right(goods)
            if len(left_goods) > 0 and len(right_goods) > 0:
                logger.debug('[捡物] 特殊情况，左右都有物品，取右边最近的物品')
                closest_goods = role.cal_closest(right_goods)

            # logger.info("[捡物] 移动到物品")
            predict_cost = get_wheel().move_start2end(role.middle_point, closest_goods.middle_point, False)
            if predict_cost > 0.2:
                # logger.info("[捡物] 持续移动到物品附近，sleep 0.1")
                time.sleep(0.2 - 0.1)
            else:
                # logger.info("[捡物] 持续移动到物品附近，sleep {:.3f}".format(predict_cost))
                time.sleep(predict_cost)
                # # TODO: 待验证捡SS物品的情况
                # if closest_goods.is_class(AIItemGoodsCS):
                #     logger.debug(f'捡SS物品: {closest_goods.is_class(AIItemGoodsCS)}')
                #     get_wheel().stop_move()
                #     if not ExecutorPicClick(ST_JWPAN, det_to=0.2).run(ctx):
                #         logger.debug('捡SS物品失败')

        # 超时异常, 可能是人物不移动,这里手动停止移动
        if to.is_timeout():
            get_wheel().stop_move()
            return False

        stop_move_flag = True
        ai_det = get_ai_result()

        # 捡物品后如果命中进入下个房间的条件,不停止移动,让其看起来更加丝滑
        if ai_det.check(include=[ItemT.Role, ItemT.GuidePost]):
            role = get_role(ai_det)
            farthest_gp = role.cal_farthest(ai_det.get_items_by_type(ItemT.GuidePost))
            forward_right = farthest_gp.middle_point.y > role.middle_point.y
            if forward_right and get_wheel().forward_right:
                logger.debug('[捡物] 检测到移动图标，且移动方向一致，不停止移动')
                stop_move_flag = False

        # 出现黑色大地特殊门
        if ctx.job_info.name == JOB_HSDD and ai_det.check(exclude=[AIItemGuideSpecial]):
            logger.debug('[捡物] 检测到特殊门，停止移动')
            stop_move_flag = True

        if stop_move_flag:
            get_wheel().stop_move()

        # if ExecMove2NextRoom().hit(ctx):
        #     if ai_result is None or ai_result.check(exclude=[AIItemGuideSpecial]):
        #
        #     stop_move_flag = False
        #
        # if not ExecMove2NextRoom().hit(ctx):
        #
        #     if ai_result is None or ai_result.check(exclude=[AIItemGuideSpecial]):
        #         get_wheel().stop_move()

        # 捡物品后直接进入下房
        # logger.debug('捡物品后尝试直接进入下房')
        # move_to_next_room(ctx)
        return True


class ExecGetSSGood(ExecutorDep):
    def __init__(self):
        super().__init__("捡SS物品")

    @property
    def dep_info(self):
        return DepInfo(
            pic_includes=[ST_JWPAN]
        )

    def _exec_optional(self, ctx: Ctx) -> bool:
        get_wheel().stop_move()
        return ExecutorTryPicClick(ST_JWPAN).run(ctx)


class ExecGetGoodBeforeExit(ExecutorDep):
    def __init__(self):
        super().__init__("退出地下城或者再次挑战前拾取物品, 等待5秒")

    @property
    def dep_info(self):
        return DepInfo(ai_includes=[], pic_includes=[ST_FHCZ])

    def _exec_optional(self, ctx: DNFCtx) -> bool:
        move_random(0.5,1)
        get_skill_mgr(ctx).skill_attack.left_down()
        Timeout(2).wait_timeout()
        get_skill_mgr(ctx).skill_attack.left_up()
        time.sleep(1)
        get_skill_mgr(ctx).skill_attack.left_down()
        Timeout(2).wait_timeout()
        get_skill_mgr(ctx).skill_attack.left_up()
        return True

if __name__ == '__main__':
    ExecMove2Goods().run(Ctx())

import time
from typing import List

from auto_easy import get_cur_timestr, logger, Timeout, ExecutorPicClick
from auto_easy.dag.executor import Executor
from auto_easy.models.ctx import DepInfo
from biz.constant import DNFCC, COMMON_MODEL
from biz.dal.button import block_with_status
from biz.det_ai.detect import get_ai_result
from biz.det_pic import *
from biz.models.battle_his import get_battle_his
from biz.models.ctx_dnf import DNFCtx
from biz.move.wheel import get_wheel
from biz.scenes import ExecutorDep, ExecutorDepEmpty, DAGAny2Town
from biz.scenes.battle.custom.exec_battle_fsdsyc1 import ExecBattleFSDSYC
from biz.scenes.battle.exec_add_room_number import ExecAddRoomNumber
from biz.scenes.battle.exec_auto_battle_base import ExecAutoBattleMonsterBase
from biz.scenes.battle.exec_auto_save import ExecAutoSave
from biz.scenes.battle.exec_battle_finish import ExecBattleFinishV2, ExecFirstRoomFinishV2
from biz.scenes.battle.exec_battle_monster_base import ExecBattleMonsterBase
from biz.scenes.battle.exec_battle_settle import ExecBattleSettle
from biz.scenes.battle.exec_black_screen import ExecBlackScreen
from biz.scenes.battle.exec_move_to_goods import ExecMove2Goods, ExecGetSSGood, ExecGetGoodBeforeExit
from biz.scenes.battle.exec_move_to_next_room import ExecMove2NextRoom
from biz.scenes.battle.exec_move_to_remote_monster import ExecMove2RemoteMonster
from biz.scenes.battle.exec_random_move import ExecRandomMove
from biz.scenes.battle.exec_repair_equipment import ExecRepairEquipment
from biz.scenes.battle.exec_resurrected_role import ExecResurrectedRole
from biz.scenes.battle.exec_turn_over_ward import ExecTurnOverWard
from biz.scenes.role_info.exec_get_role_info import ExecGetRoleInfo
from biz.skill.skill_mgr import get_skill_mgr
from biz.win_core import biz_auto, init_auto_core


class ExecBattleBase(Executor):
    def __init__(self, name, sub_executors: List[Executor], finish_executor: List[Executor],
                 monitor_executors: List[Executor] = None,
                 model_name='', finish_bf_executor:List[Executor] = None, prepare_executors:List[Executor] = None, det_to=60, battle_to=300):
        super().__init__(name)
        self.sub_executors = sub_executors
        self.sub_executors.append(ExecutorDepEmpty())
        self.finish_executor = finish_executor
        self.monitor_executors = monitor_executors if monitor_executors else []
        self.finish_bf_executor = finish_bf_executor if finish_bf_executor else []
        self.prepare_executors = prepare_executors if prepare_executors else []
        self.model_name = model_name
        self.det_to = det_to
        self.battle_to = battle_to
        biz_auto().get_model(model_name).start_init_model()

    def _hit_optional(self, ctx: DNFCtx) -> bool:
        logger.info('检测是否命中刷图条件, 检测时长: {}'.format(self.det_to))
        mdet = biz_auto().loop_find_pics([ST_STZSZAN, ST_FHCZ], min_det_num=1, to=self.det_to)
        return mdet.is_detected

    def _exec_optional(self, ctx: DNFCtx) -> bool:
        logger.info('设置当前模型为: {}'.format(self.model_name))
        logger.info('设置战斗超时时间为：{}'.format(self.battle_to))
        ctx.battle_info.name = self.name
        ctx.battle_info.to_sec = self.battle_to
        biz_auto().cur_yolo_name = self.model_name
        for execuror in self.prepare_executors:
            logger.info(f'[刷图] 调用准备执行器: {execuror.name}')
            execuror.run(ctx)

        if ctx.role_info.cc == DNFCC.DFT:
            if not ExecGetRoleInfo().run(ctx):
                logger.error('战斗依赖人物职业识别信息，但是识别失败，退出战斗')
                return False



        ctx.battle_info.battle_id = '{}_{}_{}'.format(ctx.dxc_info.name, ctx.job_info.loop_times, get_cur_timestr())

        debug_info = []
        for i in range(10):
            skills = get_battle_his(ctx).get_optimal_skills_name(role_id=-1, dxc_name='', room_number=i + 1)
            debug_info.append({'room': i + 1, '技能': skills})
        logger.debug(f'历史战斗信息: {debug_info}')

        # 计算所有子执行器的依赖，统一识别，提升效率
        dep = DepInfo()
        for executor in self.sub_executors + [self.finish_executor]:
            if issubclass(executor.__class__, ExecutorDep):
                dep.merge_other(executor.dep_info)

        # TODO: 待优化,改成prepare策略,可扩展
        get_skill_mgr(ctx).reset_dxc()
        for executor in self.sub_executors + self.finish_executor + self.monitor_executors:
            executor.reset(ctx)

        # TODO: 刷图超时
        times = 0
        while ctx.battle_info.to.not_timeout():
            one_to = Timeout(0.2)
            times += 1
            block_with_status()
            start = time.time()
            ctx.ai_det = get_ai_result()
            logger.info(
                f'[刷图] 开始第{times}次检测, 检测耗时: {time.time() - start:.3f}s, AI结果: {ctx.ai_det.print_simple_info()}')

            always_call_executor = None
            if len(ctx.exec_his) > 10:
                top20_exec = ctx.exec_his[-20:]
                if all(isinstance(item, type(top20_exec[0])) for item in top20_exec):
                    always_call_executor = top20_exec[0]

            target_executor = None
            for sub_executor in self.sub_executors:
                # logger.debug(f'调用{sub_executor.name}')
                debug_start = time.time()
                if sub_executor.hit(ctx):
                    if always_call_executor and isinstance(always_call_executor, type(sub_executor)):
                        logger.debug('连续10次重复执行({}), 本次跳过'.format(type(always_call_executor)))
                        continue
                    target_executor = sub_executor
                    break
                # logger.debug('sub_executor.hit耗时：{:.3f}s, name: {}'.format(time.time() - debug_start,sub_executor.name))

            # logger.debug('选择exector耗时：{:.3f}s'.format(time.time() - start))
            if target_executor is not None:

                ctx.exec_next = target_executor
                if len(ctx.exec_his) > 100:
                    ctx.exec_his = ctx.exec_his[-500:]

                for executor in self.monitor_executors:
                    if executor.hit(ctx):
                        ok = executor.run(ctx)
                        logger.info(f'[刷图] 调用监听器({executor.name}),结果: {ok}')

                logger.info(f'[刷图] 调用子执行器: {target_executor.name}')
                target_executor.run(ctx)
                ctx.exec_his.append(target_executor)
                ctx.exec_next = None
            logger.debug('执行exector耗时：{:.3f}s'.format(time.time() - start))

            exit_flag = False
            for finish_exec in self.finish_executor:
                if finish_exec.hit(ctx):
                    logger.info(f'[刷图] 结束刷图, 命中规则: {finish_exec.name}')
                    exit_flag = True
                    break
            logger.debug('finish_exec：{:.3f}s'.format(time.time() - start))

            if exit_flag:
                break

            # 至少0.2s一次循环
            while one_to.not_timeout():
                time.sleep(0.01)

        # 结束移动，避免不小心走到下图（比如猫卡）
        get_wheel().stop_move()
        if ctx.battle_info.to.is_timeout():
            # biz_auto().save(prefix='战斗超时')
            logger.debug('战斗超时,主动返回')
            DAGAny2Town().run(ctx)

        for executor in self.finish_bf_executor:
            logger.info(f'[刷图] 战斗结束调用执行器: {executor.name}')
            executor.run(ctx)
        return True


class ExecBattleBaseFSDSYC1(ExecBattleBase):
    def __init__(self):
        super().__init__(
            name="猫卡一图战斗",
            sub_executors=[
                ExecResurrectedRole(),
                ExecBattleFSDSYC(),
                ExecBattleMonsterBase(),
                ExecRepairEquipment(),
                ExecMove2Goods(),
                ExecTurnOverWard(),
                ExecBattleSettle(),
                # ExecMove2NextRoom(), # 猫卡1图直接退出,不移动到下个房
                ExecBlackScreen(),
                ExecRandomMove(),
            ],
            monitor_executors=[
                ExecAddRoomNumber(),
                ExecAutoSave(),
            ],
            finish_executor=[ExecFirstRoomFinishV2()],
            model_name='封印的试验场1',
        )


class BattleConf:
    def __init__(self, name, model_name, max_room_number=0,det_to=60,battle_to=300):
        self.name = name
        self.model_name = model_name
        self.max_room_number = max_room_number
        self.det_to = det_to
        self.battle_to = battle_to


class ExecCommonBattle(ExecBattleBase):
    def __init__(self, conf: BattleConf):
        self.conf = conf
        super().__init__(
            name="{}".format(self.conf.name),
            sub_executors=[
                ExecResurrectedRole(),
                ExecGetSSGood(),
                ExecBattleMonsterBase(),
                ExecMove2Goods(),
                ExecMove2RemoteMonster(),
                ExecTurnOverWard(),
                ExecBattleSettle(),
                # ExecutorPicClick(TY_CH, det_to=0),
                ExecutorPicClick(ST_TG, det_to=0),
                ExecRepairEquipment(),
                ExecMove2NextRoom(),
                ExecBlackScreen(),
                ExecRandomMove(),
            ],
            finish_executor=[
                ExecBattleFinishV2(),
            ],
            monitor_executors=[
                ExecAddRoomNumber(),
                ExecAutoSave(),
            ],
            model_name=self.conf.model_name,
            # finish_bf_executor=FinishBfExecutor(),
        )


class ExecCommonAutoBattle(ExecBattleBase):
    def __init__(self, conf: BattleConf):
        self.conf = conf
        super().__init__(
            name="{}".format(self.conf.name),
            sub_executors=[
                ExecResurrectedRole(),
                ExecGetSSGood(),
                ExecTurnOverWard(),
                ExecBattleSettle(),
                ExecutorPicClick(TY_CH, det_to=0),
                ExecutorPicClick(TY_QR, det_to=0),
                ExecutorPicClick(ST_TG, det_to=0),
                ExecAutoBattleMonsterBase(),
                ExecBlackScreen(),
                ExecRandomMove(),
            ],
            finish_executor=[
                ExecBattleFinishV2(),
            ],
            monitor_executors=[
                ExecAddRoomNumber(),
                ExecAutoSave(),
            ],
            model_name=self.conf.model_name,
            finish_bf_executor=[
                ExecGetGoodBeforeExit(),
                ExecRepairEquipment(),
                ],
            det_to=self.conf.det_to,
            prepare_executors=[
                ExecRepairEquipment(),
            ],
            battle_to=self.conf.battle_to,
        )

if __name__ == '__main__':
    init_auto_core(3)
    ctx = DNFCtx()

    # print(ExecCommonAutoBattle(conf=BattleConf(COMMON_MODEL,COMMON_MODEL)).run(ctx))
    print(ExecRepairEquipment().run(ctx))

    # ctx.dxc_info.name = constant.DXC_NSHY
    # ExecBattleNSHY().exec(ctx)
    # ctx.dxc_info.name = constant.JOB_DHXBX
    # ctx.role_info.cc = DNFCC.KBZ
    # ExecBattleBaseNYPL().run(ctx)

    # print(FinishBfExecutor().run(ctx))

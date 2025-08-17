import random
import time
from functools import lru_cache

from auto_easy import loop_until_true, ab_intersect, a_rm_ab_intersect, set_env
from auto_easy.models import Box
from auto_easy.utils import TimeSortedQueue
from auto_easy.utils import logger
from auto_easy.utils.multi_thread import concurrent_exec_functions, SharedVal, timing_thread
from biz import conf
from biz.constant import DNFCC
from biz.models.ctx_dnf import DNFCtx
from biz.scenes.role_info.exec_get_role_info import ExecGetRoleInfo
from biz.scenes.role_info.exec_match_skill import ExecMathSkill
from biz.skill.skill_model import SkillCommon, Skill50, SkillBuff, SkillAttack, SkillJumpBack, SkillBase, \
    SkillEmptyUsable
from biz.win_core import init_auto_core


class SkillMgrV2:
    def __init__(self, name="",
                 skill_buff=[],
                 skill_common=[],
                 skill_50=None,
                 skill_attack=None,
                 skill_jump=None,
                 skill_jump_back=None,
                 ):
        self.name = name
        self.skill_buff = skill_buff
        self.skill_common = skill_common
        self.skill_50 = skill_50 if skill_50 else SkillEmptyUsable()
        self.skill_attack = skill_attack
        self.skill_jump = skill_jump if skill_jump else SkillEmptyUsable()
        self.skill_jump_back: SkillJumpBack = skill_jump_back if skill_jump_back else SkillEmptyUsable()
        self.his_used_skill = TimeSortedQueue(max_size=100)
        self.cur_room_used_skill = TimeSortedQueue(max_size=100)
        self.last_release_time = 0

        # 异步检测技能是否冷却
        self.usable_skill_common = SharedVal(self.skill_common)

        self._check_skill_usable()
        timing_thread(self._check_skill_usable, 2)
        logger.info("初始化技能管理器({}), 并启动异步线程识别技能是否可用".format(self.name))

    def reset_dxc(self):
        self.reset_skill()
        self.reset_room()

    def reset_skill(self):
        for skill in self.all_skills:
            skill.reset()
        self.his_used_skill = TimeSortedQueue(max_size=100)

    def reset_room(self):
        self.cur_room_used_skill = TimeSortedQueue(max_size=100)

    @property
    def all_skills(self):
        return (self.skill_common
                + self.skill_buff
                + [self.skill_attack, self.skill_jump, self.skill_jump_back]
                + [self.skill_50]
                )

    def _check_skill_usable(self):
        # 最近N秒没有使用技能则不再运行, 避免异步线程持续采集,浪费资源
        if time.time() - self.last_release_time > 5:
            return
        # 检测小技能以及平A，平A按钮是用于判断当前是否处于释放技能期间或者被控制
        func_list = [skill.is_usable for skill in self.skill_common + [self.skill_attack]]
        results = concurrent_exec_functions(func_list)

        skill_results = results[:-1]
        attack_result = results[-1]

        usable_skills = []
        for i, usable in enumerate(skill_results):
            if usable:
                usable_skills.append(self.skill_common[i])

        # 当人物被控制或者释放技能时，所有技能是显示不可用的，这里忽略检测结果
        if not attack_result or len(usable_skills) <= 1:
            return
        self.usable_skill_common.set(usable_skills)

    def debug_print_skills(self, skills):
        items = [str(skill) for skill in skills]
        return '|'.join(items)

    def release_skill_50(self):
        start = time.time()
        self._click_skill(self.skill_50, sleep_ms=500)
        if self.skill_attack.is_usable() and self.skill_50.is_usable():
            logger.warning('[技能] 释放觉醒后, 觉醒仍然可用, 这里重新释放一遍')
            self._click_skill(self.skill_50, sleep_ms=500)

        if '天波动' in self.skill_50.name:
            time.sleep(10)
            logger.debug('阿修罗释放觉醒， sleep 10')
        logger.debug('觉醒释放完成, 耗时: {}'.format(time.time() - start))

    def jump_back(self):
        self._click_skill(self.skill_jump_back, sleep_ms=500)

    def get_skill(self, sub_name) -> SkillBase:
        for skill in self.all_skills:
            if sub_name in skill.name:
                return skill
        return None

    def release_skill_by_name(self, name):
        skill = self.get_skill(name)
        if not skill:
            return False
        if skill.is_usable():
            self._click_skill(skill)
            return True
        return False

    def release_attack(self):
        return self._click_skill(self.skill_attack)

    def release_common_skill(self, to_use=[], not_use=[]):
        # to_use: 推荐使用的技能, not_use: 推荐不使用的技能
        to_use = a_rm_ab_intersect(to_use, not_use)  #
        to_use = self._find_skill_by_names(to_use)
        not_use = self._find_skill_by_names(not_use)

        if not self.skill_attack.is_usable() and self.skill_attack.name != '空技能':
            logger.warning("[技能] 当前处于无法释放技能状态")
            return

        # 获取当前可用技能
        usable_skill = self.usable_skill_common.get(dft_val=[])
        # 获取最近3秒使用过的技能
        used_skill = self.his_used_skill.get_all(1000)

        # 求可用且最近2秒未使用的技能列表
        cand_skills = [elem for elem in usable_skill if elem not in used_skill]
        if len(cand_skills) == 0:
            logger.warning('[技能] 无任何可用技能，触发平A')
            logger.debug("[技能] usable_skill: {}".format(self.debug_print_skills(usable_skill)))
            logger.debug("[技能] used_skill: {}".format(self.debug_print_skills(used_skill)))
            self._click_skill(self.skill_attack)
            return

        # 尝试剔除不使用的技能
        if a_rm_ab_intersect(cand_skills, not_use):
            cand_skills = a_rm_ab_intersect(cand_skills, not_use)

        # 默认随机选择技能
        target = random.choice(cand_skills)

        # 优先使用to_use列表中技能
        if ab_intersect(to_use, cand_skills):
            for skill in to_use:
                if skill in cand_skills:
                    target = skill
                    logger.debug('使用优先推荐的技能: {}'.format(skill))
                    break

        # logger.info(self.debug_print_skills(target_skills))

        if not target.is_usable():
            logger.error("[技能] 选择的技能不可用({})".format(target.name))
            self.his_used_skill.put(target)
            return

        # 开始释放技能, 并根据平A键状态判断技能是否用完
        self._click_skill(target)

    def _find_skill_by_names(self, names):
        skills = []
        for skill in self.all_skills:
            if skill.name in names:
                skills.append(skill)
        return skills

    def _click_skill(self, skill: SkillBase, sleep_ms=500):
        logger.debug(f"开始点击技能: {skill.name}, {skill.click_box}")
        self.last_release_time = time.time()

        start_time = time.time()
        skill.click(sleep_ms=100)

        if skill in [self.skill_attack, self.skill_jump, self.skill_jump_back]:
            return

        loop_until_true(self.skill_attack.is_usable, 1000, 100)
        # 针对部分持续性技能，需要连续点击
        i = 0
        while skill.is_usable() and isinstance(skill,
                                               (SkillCommon, Skill50)) and self.skill_attack.is_usable() and i < 5:
            i += 1
            time.sleep(random.uniform(0.5, 1))
            if skill.is_usable():
                skill.click(sleep_ms=100)
            logger.debug('连续点击同个技能')
            # 连续点击过程中, 按键可能会瞬间变暗导致检测不到,这里持续检测
            # loop_until_true(skill.is_usable, 1000, 200)
        loop_until_true(self.skill_attack.is_usable, 5000, 200)

        elapsed_time = (time.time() - start_time)
        logger.info("[技能] 释放技能完成({}), 耗时: {:.3f}s".format(skill.name, elapsed_time))
        self.his_used_skill.put(skill)
        self.cur_room_used_skill.put(skill)

    def use_quick_flash(self, direction=0, time_limit=0):
        if not self.skill_jump_back.can_quick_flash(time_limit):
            return False

        # if time_limit > 0 and self.skill_jump_back.

        start_time = time.time()
        self.skill_jump_back.quick_flash(direction)
        for _ in range(20):
            if not self.skill_attack.is_usable():
                time.sleep(0.01)
        # time.sleep(0.1)
        logger.info("[技能] 释放技能完成(速闪), 耗时: {:.3f}s".format(time.time() - start_time))
        return True

    def release_buff(self):
        for skill in self.skill_buff:
            if skill.click_times > 0:
                continue
            usable, _ = loop_until_true(skill.is_usable, to_ms=200)
            if usable:
                self._click_skill(skill)

    def test_all(self, sleep=2):
        logger.info("开始测试技能情况")
        skills = self.all_skills
        # skills = [self.skill_50]
        for skill in skills:
            time.sleep(sleep)
            # logger.info(skill.click_box)
            if skill is None:
                continue
            logger.info("开始测试技能 {}, 可用性: {}".format(skill.name, skill.is_usable()))
            if not skill.is_usable():
                logger.info("技能不可用，跳过测试")
                continue
            self._click_skill(skill)


skill_common = [
    SkillCommon('技能1', Box(529, 382, 558, 416)),
    SkillCommon('技能2', Box(588, 379, 626, 421)),
    SkillCommon('技能3', Box(648, 379, 692, 420)),
    SkillCommon('技能4', Box(556, 334, 592, 368)),
    SkillCommon('技能5', Box(620, 332, 651, 368)),
    SkillCommon('技能6', Box(680, 332, 715, 367)),
    SkillCommon('技能7', Box(746, 330, 778, 369)),
    SkillCommon('技能8', Box(446, 388, 473, 414)),  # 状态栏第4
]
skill_buff = [
    SkillBuff('Buff1', Box(311, 385, 336, 413)),  # 状态栏第1
    SkillBuff('Buff2', Box(355, 388, 382, 416)),  # 状态栏第2
]
skill_50 = Skill50('觉醒', Box(399, 383, 429, 417))  # 状态栏第3
skill_attack = SkillAttack('平A', Box(774, 381, 813, 420))
skill_jump = SkillCommon('跳起', Box(815, 331, 842, 365))
skill_jump_back = SkillJumpBack('后跳', Box(717, 383, 747, 414))


@lru_cache(maxsize=None)
def new_skill_mgr_base():
    return SkillMgrV2(
        name="默认",
        skill_buff=skill_buff,
        skill_common=skill_common,
        skill_50=skill_50,
        skill_attack=skill_attack,
        skill_jump=skill_jump,
        skill_jump_back=skill_jump_back,
    )


skill_mgr_dict = {}


def get_skill_mgr(ctx: DNFCtx) -> SkillMgrV2:
    role_info = ctx.role_info
    if ctx.role_info.cc == DNFCC.DFT:
        logger.debug(f'未传入职业信息，返回默认技能管理器; {ctx.role_info}')
        # raise Exception('未传入职业信息')
        return new_skill_mgr_base()
    key = '{}_{}_{}'.format(role_info.cc.l3, role_info.name, role_info.sn)

    global skill_mgr_dict
    if skill_mgr_dict.get(key):
        return skill_mgr_dict[key]

    if not ctx.role_info.match_skills:
        ExecMathSkill().run(ctx)

    if not ctx.role_info.match_skills:
        logger.debug('该职业未匹配到技能，返回默认技能管理器')
        return new_skill_mgr_base()

    skills_info = ctx.role_info.match_skills

    def get_skills(type='', level=-1, name=''):
        ans = []
        for skill in skills_info:
            if type and type != skill.type:
                continue
            if level >= 0 and level != skill.level:
                continue
            if name and name not in skill.name:
                continue
            ans.append(skill)
        return ans

    def get_skill(type='', level=-1, name=''):
        ans = get_skills(type, level, name)
        return ans[0] if len(ans) > 0 else None

    skill_info_50 = get_skill(type='主动技能', level=50)
    skill_50 = None
    if skill_info_50:
        skill_50 = Skill50(skill_info_50.name, skill_info_50.match_box)

    skill_info_attack = get_skill(name='普通攻击')
    if skill_info_attack:
        conf.save_config_with_kv('普通攻击', str(skill_info_attack.match_box))
    else:
        logger.info('未匹配到普通攻击，使用历史配置')

    attack_conf = conf.load_config_by_key('普通攻击')
    skill_attack = SkillAttack('普通攻击', Box.new_boxes_by_str(attack_conf)[0])

    skill_info_jump = get_skill(name='跳跃')

    if skill_info_jump:
        skill_jump = SkillCommon(skill_info_jump.name, skill_info_jump.match_box)
    else:
        skill_jump = SkillEmptyUsable()

    skill_info_jb = get_skill(name='后跳')
    if skill_info_jb:
        skill_jump_back = SkillJumpBack(skill_info_jb.name, skill_info_jb.match_box)
    else:
        skill_jump_back = SkillEmptyUsable()

    skill_info_common = get_skills(type='主动技能')
    skill_common = []
    for skill_info in skill_info_common:
        if skill_info in [skill_info_50, skill_info_attack, skill_info_jump, skill_info_jb]:
            continue
        skill = SkillCommon(skill_info.name, skill_info.match_box)
        skill_common.append(skill)
    skill_info_buff = get_skills(type='buff技能')
    skill_buff = []
    for skill_info in skill_info_buff:
        skill = SkillBuff(skill_info.name, skill_info.match_box)
        skill_buff.append(skill)

    skill_mgr = SkillMgrV2(
        name=ctx.role_info.cc.name,
        skill_buff=skill_buff,
        skill_common=skill_common,
        skill_50=skill_50,
        skill_attack=skill_attack,
        skill_jump=skill_jump,
        skill_jump_back=skill_jump_back,
    )
    skill_mgr_dict[key] = skill_mgr
    logger.debug('生成技能管理器: {}'.format(role_info.cc))
    return skill_mgr


if __name__ == '__main__':
    # set_env('window_prefix', 'Phone-9a')
    # ctx = DNFCtx()
    init_auto_core(1)
    ctx = DNFCtx()
    succ = ExecGetRoleInfo().run(ctx)
    if not succ:
        logger.error('获取角色信息失败')
        exit(1)
    # ctx.role_info.cc = DNFCC.GMGSZ
    mgr = get_skill_mgr(ctx)
    start = time.time()
    # get_skill_mgr(ctx).release_skill_50()
    # get_skill_mgr(ctx).test_all(sleep=1)
    mgr.release_skill_by_name('50_c王强踢')

#

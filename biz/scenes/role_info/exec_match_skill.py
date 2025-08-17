import numpy as np

from auto_easy import Box, logger, timeit_decorator, PicDetConf
from auto_easy.base.find_pic.model import PicV2
from auto_easy.models.ctx import DepInfo
from biz.constant import DNFCC
from biz.det_pic.pic_name import *
from biz.models.ctx_dnf import DNFCtx
from biz.models.skill import SkillInfo
from biz.scenes import ExecutorDep
from biz.scenes.role_info.exec_get_role_info import ExecGetRoleInfo
from biz.win_core import biz_auto, init_auto_core


def contains_any(input_string, substrings):
    return any(substring in input_string for substring in substrings)


class ExecMathSkill(ExecutorDep):
    def __init__(self, show_pic=False):
        super().__init__("技能匹配")
        self.show_pic = show_pic

    @property
    def dep_info(self):
        return DepInfo()

    @timeit_decorator
    def _exec_optional(self, ctx: DNFCtx) -> bool:

        det_conf = PicDetConf()
        det_conf.box = Box(331,198,932,439)
        det_conf.expand_scale = 1

        # 偶尔会弹出手指指向技能,提示可以一键连招,导致部分技能识别不到
        mdet = biz_auto().find_pics(ST_SZTSYJLZ, det_conf)
        if mdet.is_detected:
            logger.info('提示可以一键连招，点击关闭')
            point = mdet.box.tl_point
            biz_auto().left_click(point.x - 20, point.y - 20, af_sleep=0.5)
            biz_auto().left_click(point.x - 30, point.y - 30, af_sleep=0.5)

        src_box = Box(484,95,931,421)
        prefix = '职业技能/{}'.format(ctx.role_info.cc.l3)
        pics = biz_auto().get_pics_by_prefix(prefix)
        # 删除基础技能
        pics = [pic for pic in pics if not contains_any(pic.name, ['后跳', '跳跃', '普通攻击'])]
        if len(pics) == 0:
            raise Exception(f'职业({ctx.role_info.cc.l3})没有手动采集技能信息')
        # 手动加入后跳/跳起键
        pics.append(biz_auto().get_pic(JN_HT))
        pics.append(biz_auto().get_pic(JN_TY))

        def pic_2_skill(pic: PicV2) -> SkillInfo:
            skill = SkillInfo()
            skill.name = pic.name
            skill.pic_path = pic.path
            # logger.debug(pic.det_conf.params)
            skill.type = pic.det_conf.params.get('type', '主动技能')
            level = pic.det_conf.params.get('level', '')
            skill.level = 0 if not level.isdigit() else int(level)
            return skill

        # 图片转技能
        skills = [pic_2_skill(pic) for pic in pics]
        skills = [skill for skill in skills if skill.type != '被动技能']
        skills_map = {skill.name: skill for skill in skills}

        matched = {}  # name -> SkillInfo
        # 匹配普通技能+后跳/跳起
        common_skill_names = [skill.name for skill in skills]
        for i in np.arange(0.7, 1.1, 0.01):
            logger.debug(f"{i:.2f}, 检测数量: {len(common_skill_names)}, 已匹配数量: {len(matched.keys())}")
            # new
            mdet = biz_auto().find_pics_simple(common_skill_names, sim=0.9, box=src_box, rgb=False, scale=i,
                                               expand_scale=1)
            for box in mdet.boxes:
                if box.y1 < src_box.tl_point.y:
                    logger.debug(f'{box.y1}, {src_box.tl_point.y}')
            # old
            # mdet = det_pics(common_skill_names, match_box=src_box, scale=i, sim=0.90, rgb=False)
            if mdet.is_detected:
                logger.debug(mdet.print_exists_results())
            for det in mdet.pic_det_list:
                if not det.is_detected:
                    continue
                if matched.get(det.pic.name):
                    continue
                box = det.box
                box.name = det.pic.name
                skill = skills_map[det.pic.name]
                skill.match_box = box
                skill.match_box_first = i
                matched[det.pic.name] = skill
                common_skill_names.remove(det.pic.name)

            if len(matched.keys()) >= 20 and JN_HT in matched.keys() and JN_TY in matched.keys():
                break

        # 匹配攻击
        attack_names = [
            '技能/普通攻击_{}'.format(ctx.role_info.cc.l3),
            '技能/普通攻击_{}'.format(ctx.role_info.cc.l1),
            '{}/普通攻击'.format(prefix),

        ]
        logger.debug(f'attack: {attack_names}')
        attack_skill = None
        for name in attack_names:
            if attack_skill:
                break
            if biz_auto().get_pic(name) is None:
                continue

            for i in np.arange(0.9, 2.0, 0.01):
                mdet = biz_auto().find_pics_simple(name, box=src_box, scale=i, sim=0.75, expand_scale=1)
                if not mdet.is_detected:
                    continue
                box = mdet.box
                pic = biz_auto().get_pic(name)
                attack_skill = pic_2_skill(pic)
                attack_skill.match_box = box
                attack_skill.match_box_first = i
                break

        if not attack_skill:
            raise Exception('普通攻击匹配失败')
        matched[attack_skill.name] = attack_skill

        # 解决识别重叠问题, 重叠采纳优先级: 后跳/跳跃/普通攻击 > 大面积 > 低面积
        names = matched.keys()
        del_names = set()
        for name in matched.keys():
            for other_name in matched.keys():
                if name == other_name:
                    continue
                if name in del_names or other_name in del_names:
                    continue
                box1 = matched.get(name).match_box
                box2 = matched.get(other_name).match_box
                if box1.is_overlap(box2):
                    logger.debug(f'技能重叠: {name} VS {other_name}')
                    if contains_any(name, ['普通攻击', '后跳', '跳跃']):
                        del_names.add(other_name)
                        continue
                    if contains_any(other_name, ['普通攻击', '后跳', '跳跃']):
                        del_names.add(name)
                        continue

                    if box1.area >= box2.area:
                        del_names.add(other_name)
                        continue
        logger.debug(matched.keys())
        logger.debug('删除重复的技能: {}'.format(del_names))
        for name in del_names:
            del matched[name]

        logger.info(f'匹配到的数量:{len(matched.keys())}')
        boxes = []
        for k, v in matched.items():
            logger.debug(f"{k}: {v.match_box}, {v.match_scale}")
            boxes.append(v.match_box)

        ctx.role_info.match_skills = matched.values()

        # 定义一个函数来计算两个技能框之间的距离
        def distance_between_skills(skill1, skill2):
            return skill1.match_box.get_mid_point().get_distance(skill2.match_box.get_mid_point())

        # 过滤掉距离最近技能在100之外的技能
        valid_skills = []
        for skill in ctx.role_info.match_skills:
            min_distance = float('inf')
            for other_skill in ctx.role_info.match_skills:
                if skill != other_skill:
                    distance = distance_between_skills(skill, other_skill)
                    min_distance = min(min_distance, distance)
            if min_distance <= 200:
                valid_skills.append(skill)
            else:
                logger.debug(f"淘汰距离最近技能在100之外: {skill.name}")

        ctx.role_info.match_skills = valid_skills

        # ctx.role_info.
        # biz_auto().save()
        if self.show_pic:
            biz_auto().show([v.match_box for v in valid_skills])
        # draw_rectangles(screen_img.copy(), boxes, show=True)
        return True


if __name__ == '__main__':
    init_auto_core(3)
    ctx = DNFCtx()
    # succ = ExecGetRoleInfo().run(ctx)
    # if not succ:
    #     logger.error('获取角色信息失败')
    #     exit(1)
    ctx.role_info.cc = DNFCC.DMDS


    if not ExecMathSkill(show_pic=True).run(ctx):
        logger.error('技能匹配失败')
        exit(1)

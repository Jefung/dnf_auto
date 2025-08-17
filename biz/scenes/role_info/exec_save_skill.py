import os
import re
import shutil
import time
from typing import List

import PIL

from auto_easy import Box, logger, EmptyDAG
from auto_easy.base.image.process import compare_images
from auto_easy.dag.executor import ExecutorPicClick, ExecutorTryPicClick, ExecutorPicDet
from auto_easy.dag.layer import LayerConf
from auto_easy.models.ctx import DepInfo
from biz.constant import DNFCC
from biz.det_pic.pic_name import *
from biz.models.ctx_dnf import DNFCtx
from biz.models.skill import SkillInfo
from biz.scenes import ExecutorDep
from biz.win_core import biz_auto, init_auto_core


class ExecSaveSkill(ExecutorDep):
    def __init__(self, save_dir=''):
        super().__init__("抓取技能图片")
        self.save_dir = save_dir
        self.saved_skills: List[SkillInfo] = []
        self.iterate_set = set()

    def get_pic_dir(self, ctx: DNFCtx):
        return os.path.join(self.save_dir, ctx.role_info.cc.l3)

    @property
    def dep_info(self):
        return DepInfo(
            pic_includes=[]
        )

    def _exec_optional(self, ctx: DNFCtx) -> bool:
        cc = ctx.role_info.cc
        if cc == DNFCC.DFT:
            raise Exception("invalid DNFCC")

        if ctx.role_info.level != 65:
            logger.warning('only support level 65')
            return True

        self.save_dir = os.path.join(self.save_dir, ctx.role_info.cc.l3)
        # pic_dir = self.get_pic_dir(ctx)
        if os.path.exists(self.save_dir):
            logger.info(f'already save skill, cc({cc.l3}) ')
            return True
        # else:
        #     os.mkdir(self.save_dir)
        # 进入技能页面
        if not biz_auto().find_pics(TY_JN).is_detected:
            dag = EmptyDAG('进入技能页面')
            dag.add_layers([
                ExecutorPicClick(ZJM_JS),
                ExecutorPicClick(ZJM_JN),
                ExecutorPicDet(TY_JN, det_to=3),
            ])
            dag.add_layer(
                ExecutorPicClick(TY_JNZSGBAN),
                LayerConf(skip_err=True)
            )
            if not dag.run(ctx):
                return False

        if not os.path.exists(self.save_dir):
            os.makedirs(self.save_dir)

        ExecutorTryPicClick(TY_JNZSGBAN, det_to=0.5, af_sleep=2)

        loop = 60
        for i in range(loop):
            logger.info(f'第{i}次滑动')
            ok = True
            ok = self.save_cur_skills(ctx)

            if i == loop - 1:
                break
            # time.sleep(2)
            biz_auto().reset_left_click()
            if i <= 1:
                biz_auto().mouse_move(357, 419, 357, 178, steps=20,
                                      base_delay=0.001)
            else:
                biz_auto().mouse_move(357, 420, 357, 270 + 70, steps=20,
                                      base_delay=0.001)
            time.sleep(1)
            if len(self.saved_skills) > 2 and self.saved_skills[-1].level == '65':
                break

        cnt_map = {}
        for skill in self.saved_skills:
            cnt_map[skill.level] = cnt_map.get(skill.level, 0) + 1

        lack = []
        for i in range(10, 66, 5):
            if i == 60:
                continue
            level = str(i)
            if level not in cnt_map.keys():
                lack.append(level)
                # logger.error(f'技能[{level}] 不存在')
                continue
        if len(lack) > 0:
            logger.error(f'技能缺失: {lack}')
            return False

        ExecutorTryPicClick(TY_FH).run(ctx)
        return True

    def _get_skill_type(self, box):
        skill_color_buff = '2A98B0-2A504F'
        skill_beidong = '3B814E-2C3327'
        skill_color_yellow = 'DCC151-0D174D'
        skill_color_red = 'CE9338-263832'

        ans = biz_auto().find_most_color(
            [skill_color_red, skill_color_yellow, skill_color_buff, skill_beidong],
            box=box, min_area_rate=0.05)
        if ans == skill_color_yellow:
            return '主动技能'
        if ans == skill_color_red:
            return '主动技能'
        if ans == skill_beidong:
            return '被动技能'
        if ans == skill_color_buff:
            return 'buff技能'
        return '未知技能'

    def get_skill_type(self, box: Box, scaled=True):
        ans = self._get_skill_type(box)
        logger.debug(f'box{box} --> {ans}')
        return ans

    def _get_skill_name(self) -> (str, str, PIL.Image.Image):
        # get_windal_mgr().click_point(box.get_mid_point(), after_sleep_ms=600)
        skill_name_img_origin = biz_auto().capture(Box(677, 80, 836, 104))

        lines = biz_auto().ocr(Box(677, 80, 836, 104), scale_factor=3)
        skill_name = '' if len(lines) == 0 else lines[0]
        skill_name = re.sub(r"[^\u4e00-\u9fa5a-zA-Z0-9]", "", skill_name)
        # logger.debug(f'{box} >> {skill_name} >> {skill_type}')

        if skill_name == '':
            return '', '', skill_name_img_origin

        if '级' not in skill_name:
            return '', '', skill_name_img_origin

        skill_study_times = skill_name.split('级')[0]

        skill_name = skill_name.split('级')[1]
        skill_name = re.sub(r"[^\u4e00-\u9fa5a-zA-Z]", "", skill_name)

        m = {
            '后趴': '后跳',
            '物理幂击': '物理暴击',
            '麽法幂击': '魔法暴击'
        }
        skill_name = m.get(skill_name, skill_name)
        return skill_name, skill_study_times, skill_name_img_origin

    def _match_one_skill(self, skill_level, x, y):
        #### 识别技能名称
        biz_auto().left_click(x, y)
        logger.debug('left_click')

        box = Box(x - 12, y - 12, x + 12, y + 3)
        logger.debug(f'box: {box}')
        #### 识别技能类型
        skill_type = self.get_skill_type(box)
        if skill_type == '未知技能':
            logger.debug(f'未知技能, 直接跳过')
            return

        time.sleep(1)
        skill_name, skill_study_times, skill_name_img = self._get_skill_name()
        if skill_name_img == '':
            logger.debug('名称为空,跳过')
            return
        for his in self.saved_skills:
            sim = compare_images(his.name_img, skill_name_img)
            if sim > 0.99:
                logger.debug(f'same pic: {sim}, cur: {skill_name}, his: {his.name}')
                return
        # 该行技能已经被检测过,直接跳过
        if skill_name in [skill.name for skill in self.saved_skills]:
            logger.debug(f'该行技能已经被检测过,直接跳过')
            return

        if len(skill_level) == 2 and skill_level >= '15' and skill_type == '主动技能':
            # logger.debug('box bigger')
            box = Box(x - 12, y - 12, x + 12, y + 10)

        skill = SkillInfo()
        skill.type = skill_type
        pic_name = f'{skill_level}_{skill_name}$$$level={skill_level}&type={skill.type}.bmp'
        skill.name = skill_name
        skill.name_img = skill_name_img
        skill.level = skill_level
        skill.pic_path = os.path.join(self.save_dir, pic_name)
        skill.study_times = skill_study_times
        skill.box = box
        box.name = skill_name

        for his in self.saved_skills:
            if skill.is_same(his):
                logger.debug(f'名称相似,跳过: 旧 {his.name} -> {skill_name}')
                return

        self.saved_skills.append(skill)
        cropped_image = biz_auto().capture(box)
        cropped_image.save(skill.pic_path)
        # logger.debug('save box:', box)
        logger.debug(f'save box: {box}, {skill_name}')
        logger.info(skill)

    def _match_skill_row(self, level, min_y, max_y):
        x_list = [121 + 85 * i for i in range(6)]
        y_list = [min_y + 45 + 108 * i for i in range(3)]
        y_list = [y for y in y_list if y < max_y - 50]
        for i, y in enumerate(y_list):
            id = f'{level}_row_{i}'
            if id in self.iterate_set:
                logger.debug('历史已经遍历过: {}'.format(id))
                continue
            self.iterate_set.add(id)

            for x in x_list:
                self._match_one_skill(level.replace('技能/', ''), x, y)

    def save_cur_skills(self, ctx: DNFCtx) -> bool:
        src_box = Box(74, 94, 609, 452)
        skill_levels = [JN_TYJN, JN_JBJN, JN_10, JN_15, JN_20, JN_25, JN_30, JN_35, JN_40, JN_45, JN_50, JN_55, JN_65]
        ans = biz_auto().find_pics_simple(skill_levels, sim=0.8)
        ans.filter_overlap()
        logger.debug(ans.print_exists_results())
        # return True
        for i in range(len(skill_levels)):
            p1 = skill_levels[i]
            p2 = skill_levels[i + 1] if i != len(skill_levels) - 1 else None

            # 特殊处理
            if p2 is None and ans.check(includes=[p1]):
                logger.debug(f'处理行: {p1}-{None}')
                if ans.get(p1).box.tl_point.y + 48 + 21 < src_box.rd_point.y - 10:
                    self._match_skill_row(p1, ans.get(p1).box.tl_point.y, src_box.rd_point.y)
                continue
            if ans.check(includes=[p1, p2]):
                logger.debug(f'处理行: {p1}-{p2}')
                self._match_skill_row(p1, ans.get(p1).box.tl_point.y, ans.get(p2).box.tl_point.y)
                continue
            elif '基本技能' in p1 and ans.check(includes=[p1]):
                logger.debug(f'处理行: {p1}-{None}')
                if ans.get(p1).box.tl_point.y + 48 + 21 < src_box.rd_point.y - 10:
                    self._match_skill_row(p1, ans.get(p1).box.tl_point.y, src_box.rd_point.y)
                    continue

        return True


if __name__ == '__main__':
    # 1. 使用转转买的小米手机进行技能抓取
    # 2. init 超分辨率模型
    # 3. 设置职业

    init_auto_core(3)
    save_dir = r'E:\repo\dnf_tool\biz\det_pic\pics\职业技能'
    biz_auto().get_model('SuperRes').wait_model_init()
    ctx = DNFCtx()
    ctx.role_info.cc = DNFCC.JXZS
    ctx.role_info.level = 65

    pic_dir = os.path.join(save_dir, ctx.role_info.cc.l3)
    if os.path.exists(pic_dir):
        shutil.rmtree(pic_dir)
    # pic_det_and_click(TY_FH)
    executor = ExecSaveSkill(save_dir)
    executor.run(ctx)

import re

from auto_easy import Box, logger, Timeout, PicDetConf
from auto_easy.dag.executor import ExecutorPicDet
from auto_easy.models.ctx import DepInfo
from biz.constant import DNFCC
from biz.det_pic import JS_JSXX
from biz.models.ctx_dnf import DNFCtx
from biz.scenes import ExecutorDep
from biz.win_core import biz_auto, init_auto_core


class ExecGetRoleInfo(ExecutorDep):
    def __init__(self):
        super().__init__("获取角色信息")

    @property
    def dep_info(self):
        return DepInfo(
            # pic_includes=[ZJM_XJAN, ZJM_SZAN, ZJM_YX]
        )

    def _exec_optional(self, ctx: DNFCtx) -> bool:
        # 根据头像匹配职业
        logger.debug('开始识别职业头像')
        pics = biz_auto().get_pics_by_prefix('职业头像')
        pics_name = [pic.name for pic in pics]
        det_conf = PicDetConf()
        det_conf.box = Box(0, 0, 80, 80)
        det_conf.range_scale = (0.9, 1.2, 0.02)
        det_conf.sim = 0.7
        mdet = biz_auto().find_pics(pics_name, det_conf)
        mdet.filter_overlap()
        if not mdet.is_detected:
            logger.error(f'检测不到职业头像')
            return False

        # 职业头像/剑圣:0.73<30,3,60,22>;职业头像/魔术师:0.99<21,18,49,34>
        logger.debug(mdet.print_exists_results())
        cc_name = mdet.first_det.pic.name
        cc = DNFCC.match_name(cc_name.replace('职业头像/', ''))
        ctx.role_info.cc = cc
        logger.debug(f'头像匹配图片: {cc_name}, 对应职业: {cc.l3}')

        return True
        # TODO: 暂时不检测人物名称等信息

        # 匹配角色名称, 点击左上角头像, 弹窗角色面板
        target_box = det.match_box_first.copy(0, -50)
        logger.debug(f"target_box={target_box}")
        biz_auto().left_click_in_box(target_box, af_sleep=0.5)

        if not ExecutorPicDet(JS_JSXX, det_to=10).run(ctx):
            return False
        # time.sleep(2)
        to = Timeout(10)
        level_text = ''
        while to.not_timeout():
            # 匹配等级
            lines = biz_auto().ocr(Box(192, 87, 264, 123), scale_factor=3)
            logger.debug(f"level_img ocr: {lines}")
            level_text = re.sub(r'\D', '', ''.join(lines))
            if level_text.isdigit():
                break

        if not level_text.isdigit():
            raise Exception('parse level failed')
        ctx.role_info.level = int(level_text)

        lines = biz_auto().ocr(Box(264, 53, 398, 81), scale_factor=3)

        # 例子: ['7', '', '', '村服小陈5 狂暴者', 'SU']
        def contains_chinese(s):
            return bool(re.search(r'[\u4e00-\u9fff]', s))

        filter_lines = [line for line in lines if len(line) >= 2]
        # 去除最后无中文的信息
        if len(filter_lines) >= 2 and contains_chinese(filter_lines[-1]):
            filter_lines = filter_lines[:-1]
        text = ''.join(filter_lines)
        text = text.replace('  ', ' ')
        text = text.strip()
        if len(text.split(' ')) >= 2:
            text = text.split(' ')[0]
        else:
            text = text[:-len(cc.l3)]  # 去除最后的职业名称
        ctx.role_info.name = text
        logger.debug(f"name ocr: {lines} ==> {text}")

        # 点击左上角头像, 关闭角色面板
        biz_auto().left_click_in_box(target_box)
        logger.info(f'获取角色信息: {ctx.role_info}')
        mdet = biz_auto().loop_find_pics_not_exists(JS_JSXX)
        return not mdet.is_detected


def match_last_part(input_str, target_list):
    """
    匹配字符串最后部分，与目标数组中长度一致且最相似的元素。

    :param input_str: 输入的字符串 A
    :param target_list: 目标数组 B
    :return: (匹配的最后部分, 最相似的目标元素)
    """
    for t in target_list:
        if input_str.endswith(t):
            print(t, t)
            return t, t

    # 计算每个目标词的相似度
    sim = []
    for t in target_list:
        if len(input_str) < len(t):
            sim.append(0)
            continue
        str1 = input_str[- len(t):]
        str2 = t
        matching_count = sum(1 for a, b in zip(str1, str2) if a == b)
        sim.append(matching_count / len(str1))
    if not sim:
        return '', ''

    max_index = sim.index(max(sim))
    target = target_list[max_index]
    return input_str[-len(target):], target


if __name__ == '__main__':
    init_auto_core(1)
    ExecGetRoleInfo().run(DNFCtx())

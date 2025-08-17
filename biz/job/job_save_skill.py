import os.path
import shutil
import time

from auto_easy import logger, set_env
from biz.constant import DNFCC
from biz.job.job_base import JobBase
from biz.models.ctx_dnf import DNFCtx
from biz.scenes.role_info.exec_choose_role import ExecChooseRole, dag_enter_role_choose
from biz.scenes.role_info.exec_get_role_info import ExecGetRoleInfo
from biz.scenes.role_info.exec_save_skill import ExecSaveSkill


class JobSaveSkill(JobBase):
    def __init__(self, role_number):
        super().__init__(name="存储角色技能")
        self.role_number = role_number

    def prepare(self, ctx: DNFCtx) -> bool:
        return True
        # return check_in_town(ctx)

    def start(self, ctx: DNFCtx) -> bool:
        # 选择角色
        if not dag_enter_role_choose.run(ctx):
            return False
        return ExecChooseRole(self.role_number).run(ctx)

    def exec(self, ctx: DNFCtx) -> bool:
        # 获取角色信息
        # 扫描并保持角色技能
        time.sleep(1)
        if not ExecGetRoleInfo().run(ctx):
            return False
        save_dir = r'E:\repo\dnf_tool\biz\det_pic\pics\职业技能'

        # todo: 临时补丁
        if ctx.role_info.cc == DNFCC.DAHT or ctx.role_info.cc == DNFCC.SH or ctx.role_info.cc == DNFCC.LN:
            return True
        target_dir = os.path.join(save_dir, ctx.role_info.cc.l3)
        if os.path.exists(target_dir):
            logger.debug('临时补丁, 删除目录: {}'.format(target_dir))
            shutil.rmtree(target_dir)

        if not ExecSaveSkill(save_dir).run(ctx):
            return False
        time.sleep(5)
        return True

    def finish(self, ctx: DNFCtx) -> bool:
        return True

    def quit(self, ctx: DNFCtx) -> bool:
        return True


if __name__ == '__main__':
    set_env('window_prefix', 'Phone-9a')
    ctx = DNFCtx()
    # JobSaveSkill(7).run(ctx)
    for i in range(1, 12):
        if not JobSaveSkill(i).run(ctx):
            print('---')

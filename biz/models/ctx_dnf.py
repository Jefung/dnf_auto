import time

from auto_easy import Timeout
from auto_easy.models import MYoloItem
from auto_easy.models.ctx import Ctx
from biz.constant.character_class import DNFCC
from biz.models.skill import SkillInfo


class JobInfo:
    def __init__(self, name=''):
        # self.id = str(uuid.uuid1()).replace(' ', '')
        self.name = name
        self.loop_times = 0


class RoleInfo:
    def __init__(self):
        self.id = -1
        self.cc = DNFCC.DFT  # 角色职业
        self.name = ''
        self.sn = 0  # 第几个角色
        self.level = 0
        self.match_skills: list[SkillInfo] = []
        self.no_pl = False

    def __str__(self):
        return f'角色{self.sn}({self.cc.l3},{self.name},{self.level}级)'


class DxcInfo:
    def __init__(self):
        self.world_map_l1 = ''  # 如阿拉德大陆/天界
        self.world_map_l2 = ''  # 如贝尔玛尔北部
        self.world_map_l3 = ''  # 如洛兰
        self.level = ''  # 如冒险
        self.dxc_map = ''  # 如封锁的试验场
        self.dxc_sub_map = ''  # 如封锁的试验场1
        self.pl_rs = False  # 是否燃烧疲劳
        self.jy = False  # 是否可交易

    @property
    def name(self):
        return self.dxc_sub_map

    def __str__(self):
        return f'地下城({self.name})'


class BattleInfo:
    def __init__(self):
        self.name = ''
        self.battle_id = 'default_battle_id'
        self.room_number = 1
        self._to_sec = 24 * 3600
        self._to = Timeout(self._to_sec)
        self.move_to_sec = 20
        self.wall_width = 100

        self.auto_save_interval = 0
        self.auto_save_last_time = time.time()

        self.need_get_good = True

    @property
    def to_sec(self):
        return self._to_sec

    @to_sec.setter
    def to_sec(self, value):
        self._to_sec = value
        self._to = Timeout(self._to_sec)

    @property
    def to(self):
        return self._to


class BackpackInfo:
    def __init__(self):
        self.sale_l1 = True
        self.sale_l2 = True
        self.sale_l3 = False
        self.sale_l4 = False
        self.sale_l5 = False
        self.sale_l6 = False
        self.decomp_l1 = False
        self.decomp_l2 = False
        self.decomp_l3 = True
        self.decomp_l4 = False
        self.decomp_l5 = False
        self.decomp_l6 = False


class ShenMiShangDianBuyConf:
    def __init__(self):
        self.yinzhang = True
        self.tiaozhengxiang = False
        self.luyantang = False
        self.zhangyuwanzi = False
        self.jinsexiaojingti = False
        self.huizhang = False
        self.shuqianghuizhang = False
        self.chongwubinggan = False


class DNFCtx(Ctx):
    def __init__(self) -> object:
        super().__init__()
        self.id = -1
        self.ai_det: MYoloItem = MYoloItem([])
        self.ai_det.create_ts = 0
        self.job_info: JobInfo = JobInfo()
        self.role_info: RoleInfo = RoleInfo()
        self.dxc_info: DxcInfo = DxcInfo()
        self.battle_info: BattleInfo = BattleInfo()
        self.backpack_info: BackpackInfo = BackpackInfo()
        self.exec_his = []  # 已经执行过的策略
        self.exec_next = None  # 下一个准备执行的策略
        self.shenmishangdian_buy: ShenMiShangDianBuyConf = ShenMiShangDianBuyConf()

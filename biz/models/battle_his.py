# TODO: 后续优化成配置模块
import json
import os
import pickle
import time
from functools import lru_cache
from typing import List

from auto_easy import timeit_decorator, logger
from biz.models.ctx_dnf import DNFCtx

conf_dir = os.path.join(os.environ.get('APPDATA'), 'dnf_tool')
if not os.path.exists(conf_dir):
    os.makedirs(conf_dir)


class HisBattleRecord:
    def __init__(self, role_id=0, dxc_name='', dxc_battle_id='', room_number=0, skills_name=[]):
        self.create_ts = time.time()
        self.role_id = role_id
        self.dxc_name = dxc_name
        self.dxc_battle_id = dxc_battle_id
        self.room_number = room_number
        self.skills_name = skills_name

    @property
    def id(self):
        return f'{self.dxc_battle_id}-{self.room_number}'


class HisBattleList:
    def __init__(self):
        self.his_list: List[HisBattleRecord] = []

    def insert(self, record: HisBattleRecord):
        # 避免重复插入,一个房间只能插入一条, 这里进行合并
        for rec in self.his_list[::-1]:
            if rec.id == record.id:
                for name in record.skills_name:
                    if name not in rec.skills_name:
                        rec.skills_name.append(name)
                return False
        self.his_list.append(record)
        return True

    def get_optimal_skills_name(self, role_id, dxc_name, room_number) -> List[str]:
        records = self.get_his_list(role_id, dxc_name, room_number, end_time=time.time() - 30)
        for record in records[:3]:
            if len(record.skills_name) <= 1:
                return record.skills_name

        for record in records[:3]:
            if len(record.skills_name) <= 2:
                return record.skills_name
        return []

    def get_his_list(self, role_id, dxc_name, room_number, end_time=-1.0) -> List[HisBattleRecord]:
        ls = []
        for rec in self.his_list:
            if end_time >= 0 and rec.create_ts >= end_time:
                continue
            if rec.role_id == role_id and rec.dxc_name == dxc_name and rec.room_number == room_number:
                ls.append(rec)
        ls = sorted(ls, key=lambda x: x.create_ts, reverse=True)  # 降序排序
        return ls

    @timeit_decorator
    def save(self, file_path):
        with open(file_path, 'wb') as f:
            pickle.dump(self, f)

        # logger.info('写入配置: {}'.format(file_path))
        # logger.debug('配置信息: {}'.format(self.his_list[0].skills_name))
        # logger.debug('配置信息: {}'.format(str(self)))

    def load(self, file_path):
        if not os.path.exists(file_path):
            return
        logger.debug('加载配置: {}'.format(file_path))
        with open(file_path, 'rb') as f:
            loaded_obj = pickle.load(f)
        self.his_list = loaded_obj.his_list

    def __str__(self):
        ls = [rec.__dict__ for rec in self.his_list]
        return json.dumps(ls)


@lru_cache(maxsize=None)
def _get_battle_his(role_name):
    battle_his_path = os.path.join(conf_dir, 'battle_his_records.pickle')
    battle_his = HisBattleList()
    battle_his.load(battle_his_path)
    logger.debug(f'初始化历史战斗信息: {battle_his_path}')
    return battle_his


def get_battle_his(ctx: DNFCtx):
    return _get_battle_his(ctx.role_info.name)

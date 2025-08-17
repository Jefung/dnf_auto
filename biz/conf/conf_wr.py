import json
import os

from auto_easy import logger
from biz.win_core import biz_auto, init_auto_core

app_name = "dnf_tool"
conf_cache = {}

def save_config(config: dict):
    """
    将配置字典以JSON格式保存到应用的配置目录中。

    参数:
    config (dict): 需要保存的配置字典。
    app_name (str): 应用名称，用于创建配置目录。
    filename (str): 配置文件名，默认config.json。
    """
    global app_name,conf_cache
    filename = biz_auto().get_text()+"_config.json"
    # 获取用户配置目录，跨平台兼容
    config_dir = os.path.join(os.path.expanduser("~"), f".{app_name}")
    os.makedirs(config_dir, exist_ok=True)

    config_path = os.path.join(config_dir, filename)
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=4)
    config_cache = config
    logger.info(f'配置文件写入：{config_path}, 配置内容：{config}')

def load_config() -> dict:
    """
    从应用的配置目录加载JSON格式的配置。

    参数:
    app_name (str): 应用名称，用于定位配置目录。
    filename (str): 配置文件名，默认config.json。

    返回:
    dict: 读取的配置字典，文件不存在时返回空字典。
    """
    global conf_cache
    if conf_cache is not None and len(conf_cache.keys()) > 0:
        return conf_cache

    filename = biz_auto().get_text()+"_config.json"

    config_path = os.path.join(os.path.expanduser("~"), f".{app_name}", filename)

    if not os.path.exists(config_path):
        return {}

    with open(config_path, "r", encoding="utf-8") as f:
        conf_cache = json.load(f)
        logger.info(f'配置文件读取：{config_path}, 配置内容：{conf_cache}')

        return conf_cache

def load_config_by_key(key, dft_val=None):
    conf = load_config()
    return conf.get(key,dft_val)

def save_config_with_kv(key,val):
    conf = load_config()
    conf[key] = val
    save_config(conf)

if __name__ == '__main__':
    init_auto_core(1)
    print(load_config_by_key('key1',-1))
    print(load_config())
    save_config_with_kv('key1',999)
    print(load_config_by_key('key1',-1))
    save_config_with_kv('key2',222)
    print(load_config())

    pass
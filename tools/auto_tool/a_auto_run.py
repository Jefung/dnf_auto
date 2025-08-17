import time

from auto_easy import timing_thread
from biz.win_core import init_auto_core
from tools.auto_tool.auto_gen_pic_name import gen_pic_names_one

if __name__ == '__main__':
    init_auto_core(2)
    # timing_thread(det_one, 10)
    # timing_thread(capture_one, 1)
    timing_thread(gen_pic_names_one, 1)
    # async_thread(biz_auto().start_rpc_server)

    while True:
        time.sleep(10)

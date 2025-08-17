import threading
import time
import tkinter as tk

import pyautogui

from auto_easy import func_cache_ignore_args
from auto_easy.utils import logger

# 全局变量用于存储状态
is_running = True


def toggle_state():
    """切换按钮状态以及对应变量的值"""
    global is_running
    is_running = not is_running
    if is_running:
        button.config(text="停止")
    else:
        button.config(text="启动")


def gui_thread():
    """在子线程中运行的GUI相关逻辑"""
    global root, button
    root = tk.Tk()
    button = tk.Button(root, text="停止", command=toggle_state)
    button.pack()
    root.update()
    # 获取按钮在屏幕上的坐标位置
    x, y = root.winfo_rootx() + button.winfo_x(), root.winfo_rooty() + button.winfo_y()
    # 移动鼠标到按钮位置
    pyautogui.moveTo(x + 10, y + 10, duration=0.1)

    root.mainloop()


@func_cache_ignore_args()
def async_run_gui():
    logger.info("创建并启动运行GUI的子线程")
    # 创建并启动运行GUI的子线程
    gui_t = threading.Thread(target=gui_thread)
    gui_t.daemon = True
    gui_t.start()


def get_status_running() -> bool:
    async_run_gui()
    global is_running
    return is_running


def block_with_status():
    if get_status_running():
        return False
    while not get_status_running():
        time.sleep(0.1)
    return True


if __name__ == "__main__":
    # async_run_gui()
    while True:
        block_with_status()
        print(f"当前状态: {'运行中' if get_status_running() else '已停止'}")
        time.sleep(0.5)

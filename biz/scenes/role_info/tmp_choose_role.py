from auto_easy import set_env
from biz.scenes.role_info.exec_choose_role import debug_change_role

if __name__ == '__main__':
    debug_change_role('Phone-VB', 7, 14, need_pl=True)
    set_env('window_prefix', 'Phone-VB')
    # biz_auto().simple_mouse_move(400,215,distance=50,direction=Direction.UP)
    # biz_auto().simple_mouse_move(400,215,distance=50,direction=Direction.UP)
    # biz_auto().simple_mouse_move(400,215,distance=50,direction=Direction.UP)

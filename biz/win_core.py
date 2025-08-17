import logging
import os.path

from auto_easy import get_env, set_env, func_cache_ignore_args, ExecutorPicClick
from auto_easy.base.ai import OCR
from auto_easy.base.ai.ai_yolo import ModelConf, AIYoloV5
from auto_easy.base.image.draw import draw_rectangles
from auto_easy.core.core import CoreConf, AutoCore, set_auto_core
from auto_easy.global_log import set_log_2_console, set_log_2_file
from biz.constant import JOB_DGSYS, JOB_YHDT, JOB_NYPL, JOB_YFZC, JOB_WXJT, JOB_ADGD, JOB_SFDSYC1, JOB_XBSY, JOB_HSDD, \
    JOB_XDTX, COMMON_MODEL
from biz.det_pic import *
from biz.models.ctx_dnf import DNFCtx


# from auto_easy import AutoCore

def init_auto_core(prefix):
    if isinstance(prefix, int):
        m = {
            1: 'a1-',
            2: 'a2-',
            3: 'a3-',
        }
        set_env('window_prefix', m[prefix])
    else:
        set_env('window_prefix', prefix)
    biz_auto()


@func_cache_ignore_args()
def biz_auto() -> AutoCore:
    # 设置日志
    if get_env('window_prefix', '') == '':
        raise Exception("User init_auto_core(1) to init biz_auto")

    set_log_2_console(logging.DEBUG)
    set_log_2_file(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/log",
        get_env('window_prefix', 'Phone-9a'),
        logging.DEBUG
    )
    root_path = os.path.dirname(os.path.dirname(__file__))
    static_source_dir = os.path.join(root_path, 'statics')

    # 初始化Yolo模型

    conf = CoreConf()
    conf.window_id = get_env('window_prefix', 'Phone-9a')
    conf.pic_dir = os.path.join(os.path.dirname(__file__), 'det_pic/pics')
    conf.pic_save_dir = r'C:\Users\Administrator\Desktop\自动截图'
    conf.models = [
        # SuperRes(),
        OCR(),
        AIYoloV5(ModelConf(JOB_SFDSYC1, os.path.join(static_source_dir, 'yolov5m_fydsyc1.pt'),pre_load=True)),
        AIYoloV5(ModelConf('轮盘', os.path.join(static_source_dir, 'yolov5s_lp.pt'), pre_load=True)),
        AIYoloV5(ModelConf(COMMON_MODEL, os.path.join(static_source_dir, 'yolov5m_common.pt'), pre_load=True)),
    ]
    conf.item_model_dir = os.path.join(root_path, 'biz/models')
    auto_core = AutoCore(conf)

    # 注册auto_core
    set_auto_core(auto_core)

    auto_core.set_client_width_then_height(954, 420)  # 本机可识别的宽高954,459

    return auto_core


# @timeit_decorator
def interval_pic_find_save(core: AutoCore):
    pics = core.get_all_pics(prefix_excludes=['职业技能', '职业头像'])
    img = core.capture_window()
    mdet = core.find_pics(pics)
    draw_img = draw_rectangles(img, mdet.boxes, use_name=True)
    core.save('pic_find', img=draw_img)


if __name__ == '__main__':
    init_auto_core(3)
    biz_auto().debug_find_pics_and_show(
        [ZJM_MRRW],
        # src_path=r'C:\Users\Administrator\Desktop\自动截图\a3-9a72297b\DAG执行失败_通过委托进入-委托西部深渊_20250422_220619_668.bmp'
    )

    # biz_auto().get_model(JOB_WXJT).start_init_model()
    # biz_auto().get_model(JOB_YHDT).start_init_model()
    # biz_auto().get_model(JOB_YFZC).start_init_model()
    # biz_auto().get_model(RW_JXZ).start_init_model()
    # biz_auto().get_model(JOB_YHDT).wait_model_init()
    #
    # biz_auto().get_model(JOB_SFDSYC1).test_close_mode()
    # biz_auto().get_model(JOB_SFDSYC1).wait_model_init()
    # biz_auto().get_model(JOB_SFDSYC1).test_close_mode()
    # biz_auto().get_model(JOB_SFDSYC1).wait_model_init()
    # biz_auto().get_model(JOB_SFDSYC1).test_close_mode()
    # biz_auto().get_model(JOB_SFDSYC1).wait_model_init()

    # set_log_2_console(logging.DEBUG)
    # root_path = os.path.dirname(os.path.dirname(__file__))
    # static_source_dir = os.path.join(root_path, 'statics')
    # m = AIYoloV5(ModelConf(JOB_SFDSYC1, os.path.join(static_source_dir, 'yolov5m_fydsyc1.pt'),pre_load=True))
    # print('wait_model_init')
    # m.wait_model_init()
    # time.sleep(10)
    # print('start_init_model')
    # m.start_init_model()
    # print('------------')
    #
    # # init_auto_core(1)
    # while True:
    #     pass

    # pics = [ST_SZTSYJLZ]
    # det = biz_auto().debug_find_pics(r'C:\Users\Administrator\Desktop\自动截图\Phone-VBJDU18A26017531\装备选项_20250315_232639_804.bmp',
    #                                  pics)
    # print(det.boxes)
    # ExecutorPicClick(TY_CH, det_to=0).run(DNFCtx())


    # while True:

    # biz_auto().debug_find_pics_and_show([ST_FHCZ])

    # det=biz_auto().loop_find_pics_not_exists([JS_PL0])
    # print(det.is_detected)

    # print('----')
    # biz_auto().save(prefix='test')
    # logger.debug('test log')

    # pics = [BB_CS,BB_WFCS]

    # ai = biz_auto().yolo_predict('阿登高地')
    # print(ai)
    # ExecutorPicClick(ZJM_SZAN,).run(Ctx())
    # pics = [ZJM_SZAN]
    # # biz_auto().show()
    # ans = biz_auto().debug_find_pics(r'C:\Users\Administrator\Desktop\自动截图\Phone-a726e312\装备选项_20250309_233330_549.bmp',pics)
    # ans = biz_auto().loop_find_pics(pics, to=1, min_det_num=1)
    # print(ans)

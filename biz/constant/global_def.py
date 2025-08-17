import os

AI_NAME_Juese = '人物'
AI_NAME_Monster_Prefix = '哥布林'

WHEEL_SCOPE_STR = "136,305,245,418"
WHEEL_SCOPE_ARR = WHEEL_SCOPE_STR.split(',')
WHEEL_LEFT_TOP_X = int(WHEEL_SCOPE_ARR[0])
WHEEL_LEFT_TOP_Y = int(WHEEL_SCOPE_ARR[1])
WHEEL_RIGHT_LOW_X = int(WHEEL_SCOPE_ARR[2])
WHEEL_RIGHT_LOW_Y = int(WHEEL_SCOPE_ARR[3])

JOB_DHXBX = '夺回西部线'
JOB_ADGD = '阿登高地'
JOB_SFDSYC1 = "封印的试验场1"
JOB_WXJT = '原始祭坛'
JOB_NYPL = '诺伊佩拉'
JOB_DGSYS = '帝国实验室'
JOB_YHDT = '永恒冻土'
JOB_YFZC = '巨蜂之巢'
JOB_XBSY = '西部深渊'
JOB_HSDD = '黑色大地'
JOB_XDTX = '小队突袭'

JOB_SY_BZYJS = '深渊暴走研究所'

COMMON_MODEL = '通用模型'

DXC_NSHY = '纳斯哈伊'
DXC_FSDSYC1 = '选择地下城/封印的试验场1图'  # TODO: 临时

BIZ_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIZ_TEST_PIC_DIR = os.path.join(BIZ_DIR, 'test_pics')


def get_biz_test_pic(pic_name):
    return os.path.join(BIZ_TEST_PIC_DIR, pic_name)

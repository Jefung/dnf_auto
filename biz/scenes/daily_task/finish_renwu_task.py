from auto_easy import DAG, ExecutorPicClick, Ctx
from biz.det_pic import *
from biz.models.ctx_dnf import DNFCtx
from biz.win_core import init_auto_core


class DAGFinishRenwu(DAG):
    def __init__(self):
        super().__init__('外传任务跳过')

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_RW))
        self.add_layer(ExecutorPicClick(RW_WZ))
        self.add_layer(ExecutorPicClick(RW_WCGQDRW))
        self.add_layer(ExecutorPicClick(RW_ZDWC))
        self.add_layer(ExecutorPicClick(RW_WCGQDRW))
        self.add_layer(ExecutorPicClick(RW_ZDWC))
        self.add_layer(ExecutorPicClick(RW_WCGQDRW))
        self.add_layer(ExecutorPicClick(RW_ZDWC))
        self.add_layer(ExecutorPicClick(RW_WCGQDRW))
        self.add_layer(ExecutorPicClick(RW_ZDWC))

class DAGFinishZhuxian(DAG):
    def __init__(self):
        super().__init__('主线任务跳过')

    def _init_layer(self, ctx: DNFCtx):
        self.add_layer(ExecutorPicClick(ZJM_RW))
        self.add_layer(ExecutorPicClick(RW_ZX))
        self.add_layer(ExecutorPicClick(RW_WCGQDRW))
        self.add_layer(ExecutorPicClick(RW_ZDWC))
        self.add_layer(ExecutorPicClick(RW_WCGQDRW))
        self.add_layer(ExecutorPicClick(RW_ZDWC))
        self.add_layer(ExecutorPicClick(RW_WCGQDRW))
        self.add_layer(ExecutorPicClick(RW_ZDWC))
        self.add_layer(ExecutorPicClick(RW_WCGQDRW))
        self.add_layer(ExecutorPicClick(RW_ZDWC))


if __name__ == '__main__':
    init_auto_core(3)
    print(DAGFinishZhuxian().run(Ctx()))

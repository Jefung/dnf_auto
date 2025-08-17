from unittest import TestCase

from biz.models.ctx import Ctx

from biz.scenes.battle.exec_repair_equipment import ExecRepairEquipment


class TestExecRepairEquipment(TestCase):
    def test_exec(self):
        ExecRepairEquipment().exec(Ctx())

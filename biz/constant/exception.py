class ExcTimeout(Exception):
    def __init__(self, message):
        super().__init__(message)


class ExcNoRole(Exception):
    def __init__(self, message="未识别到人物"):
        super().__init__(message)


class ExcNoMonster(Exception):
    def __init__(self, message="未识别到怪物"):
        super().__init__(message)


class ExecNoAIItem(Exception):
    def __init__(self, message="默认值"):
        super().__init__("未找到AI识别Item(%s)".format(message))

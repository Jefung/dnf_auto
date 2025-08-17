import tkinter as tk
from tkinter import messagebox
from tkinter import ttk

from tools.yolo_tools_v2.rename_tag_id import del_label_line


# 模拟工具函数
def add(a, b):
    return a + b


def subtract(a, b):
    return a - b


def multiply(a, b):
    return a * b


def divide(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        return "Error: Division by zero"


# 工具函数的列表，每个工具函数包含名称和参数
functions = [
    {"function_name": "删除标签", "parameters": ["项目", "标签ID"]},
    {"function_name": "Subtract", "parameters": ["a", "b"]},
    {"function_name": "Multiply", "parameters": ["a", "b"]},
    {"function_name": "Divide", "parameters": ["a", "b"]}
]


def on_closing():
    print("Window is closing.")
    root.quit()  # 调用 quit() 来退出程序


# 创建主窗口
root = tk.Tk()
root.title("函数工具页面")
root.geometry("800x600")
root.configure(bg="#f0f0f0")
# 绑定关闭事件
root.protocol("WM_DELETE_WINDOW", on_closing)
# 设置字体样式
font_style = ("Helvetica", 12)

# 创建一个框架来存放输入控件和按钮，顶部区域
input_frame = tk.Frame(root, width=1000, height=200, bg="#f0f0f0")
input_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=10)

# 创建一个框架来存放结果区域和滚动条，底部区域
result_frame = tk.Frame(root, bg="#f0f0f0")
result_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)

# 创建一个Text控件来显示结果，并且设置为可滚动
result_text = tk.Text(result_frame, height=20, width=200, wrap=tk.WORD, font=("Helvetica", 12), bg="#f8f8f8", fg="#333",
                      bd=2, relief="solid")
result_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

# 创建一个滚动条
scrollbar = tk.Scrollbar(result_frame, command=result_text.yview)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
result_text.config(yscrollcommand=scrollbar.set)

# 用于存储每个函数的输入框
entry_widgets = {}


# 按钮点击事件
def on_run_button_click(function, entries):
    try:
        # 获取输入的参数值
        params = [entries[param].get() for param in function["parameters"]]

        # 根据函数名调用相应的函数
        if function["function_name"] == "删除标签":
            result = del_label_line(*params)
        elif function["function_name"] == "Subtract":
            result = subtract(*params)
        elif function["function_name"] == "Multiply":
            result = multiply(*params)
        elif function["function_name"] == "Divide":
            result = divide(*params)

        # 在结果文本框中显示结果
        result_text.delete(1.0, tk.END)  # 清空文本框
        result_text.insert(tk.END, f"结果: {result}")  # 显示结果
    except ValueError:
        messagebox.showerror("输入错误", "请确保所有输入都是数字。")


# 动态生成函数输入框
row = 0
for func in functions:
    # 每个函数一行
    label = ttk.Label(input_frame, text=func["function_name"], width=15, anchor="w", font=font_style)
    label.grid(row=row, column=0, padx=10, pady=5, sticky="w")

    # 存储该函数的输入框
    entries = {}

    # 创建每个函数的参数输入框
    for col, param in enumerate(func["parameters"], start=1):
        entry = ttk.Entry(input_frame, width=15, font=font_style)
        entry.grid(row=row, column=col, padx=5, pady=5)
        entries[param] = entry

    # 存储每个函数的输入框
    entry_widgets[func["function_name"]] = entries

    # 创建"运行"按钮
    run_button = ttk.Button(input_frame, text="运行", width=20,
                            command=lambda f=func, e=entries: on_run_button_click(f, e))
    run_button.grid(row=row, column=len(func["parameters"]) + 1, padx=10, pady=5)
    row += 1

# 调整底部结果区域的行和列权重
root.grid_rowconfigure(0, weight=1)  # 让输入区域自适应占据剩余空间
root.grid_rowconfigure(1, weight=0)  # 结果区域固定在底部

# 启动 Tkinter 事件循环
root.mainloop()

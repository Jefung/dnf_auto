import tkinter as tk
from tkinter import messagebox


# 示例的工具函数
def function1(param1, param2, param3, param4):
    return f"Result of function1: {param1}, {param2}, {param3}, {param4}"


def function2(para1, para2, para3, para4):
    return f"Result of function2: {para1}, {para2}, {para3}, {para4}"


# 存储工具函数及其参数的列表
functions = [
    {'function_name': 'function1', 'param_names': ['param1', 'param2', 'param3', 'param4']},
    {'function_name': 'function2', 'param_names': ['para1', 'para2', 'para3', 'para4']}
]

# 计算各种最大长度
max_function_name_length = max(len(info['function_name']) for info in functions)
max_param_name_length = max(
    len(param_name) for function_info in functions for param_name in function_info['param_names'])
button_width = 8  # 运行按钮的固定宽度


def run_function(function_info):
    function_name = function_info['function_name']
    param_names = function_info['param_names']

    params = []
    for param_name in param_names:
        param_value = globals()[f"{param_name}_entry"].get()
        params.append(param_value)

    selected_function = globals()[function_name]
    try:
        result = selected_function(*params)
        result_text.delete('1.0', tk.END)
        result_text.insert(tk.END, result)
    except Exception as e:
        messagebox.showerror("Error", str(e))


root = tk.Tk()
root.title("Tool Functions")

# 设置字体
font = ("Helvetica", 12)

input_frame = tk.Frame(root, bg="#f0f0f0")  # 背景颜色
input_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

result_text = tk.Text(root, height=10, width=50, font=font)  # 字体
result_text.pack(side=tk.BOTTOM)

for function_info in functions:
    function_name = function_info['function_name']
    param_names = function_info['param_names']
    function_row = tk.Frame(input_frame, bg="#e0e0e0", padx=10, pady=5)  # 行的背景颜色和内边距
    # 不再使用 pack 布局，改为 grid 布局
    function_row.grid(row=functions.index(function_info), column=0, sticky='ew')

    # 函数名标签，使用固定宽度
    function_label = tk.Label(function_row, text=function_name.ljust(max_function_name_length), anchor='w', font=font,
                              bg="#e0e0e0")  # 字体和背景颜色
    function_label.grid(row=0, column=0, sticky='w')

    column_index = 1  # 用于跟踪列位置，从 1 开始，因为 0 列留给函数名
    for param_name in param_names:
        # 参数名标签，使用固定宽度
        param_label = tk.Label(function_row, text=param_name.ljust(max_param_name_length), anchor='w', font=font,
                               bg="#e0e0e0")  # 字体和背景颜色
        param_label.grid(row=0, column=column_index * 2, sticky='w')  # 使用 grid 布局并设置列跨度为 2

        globals()[f"{param_name}_entry"] = tk.Entry(function_row, font=font)  # 字体
        globals()[f"{param_name}_entry"].grid(row=1, column=column_index * 2, sticky='w')  # 使用 grid 布局并设置列跨度为 2
        column_index += 1

    run_button = tk.Button(function_row, text="Run", width=button_width, font=font, bg="#4CAF50", fg="white",
                           command=lambda info=function_info: run_function(info))  # 为按钮添加正确的 command 函数
    run_button.grid(row=0, rowspan=2, column=column_index * 2, sticky='e')  # 使用 grid 布局并跨越两行

root.mainloop()

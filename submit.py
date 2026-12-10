# -*- coding: utf-8 -*-
"""
MBCS103 - Python програмчлалын үндэс
Лабораторийн ажил: ТООНЫ МАШИН (GUI)

Ашигласан лекцүүд:
  12-р долоо хоног - Tk цонх, Label, Entry, StringVar, bind("<Return>"), grid()
  13-р долоо хоног - Button, command, lambda (t=text), global, config(), state, messagebox
  14-р долоо хоног - ttk.Combobox (readonly, current(), get(), <<ComboboxSelected>>)
  15-р долоо хоног - Checkbutton, BooleanVar, IntVar (onvalue/offvalue), trace_add()

Байршил: бүх widget grid()-ээр x, y тэнхлэгийн дагуу байрлана.
  x тэнхлэг -> column (багана): зүүнээс баруун тийш 0, 1, 2, 3
  y тэнхлэг -> row (мөр):       дээрээс доош 0, 1, 2, ...
Нэг цонхонд pack() болон grid()-ийг хольж болохгүй, тиймээс зөвхөн grid() ашиглав.

Гарын товчоор бас ажиллана:
  0-9  .  +  -  *  /  %   Enter (=)   Backspace (←)   Esc (C)   Delete (CE)

Анхаар: файлаа tkinter.py гэж нэрлэж болохгүй (модулийг дарж бичнэ).
"""

import math
import tkinter as tk
from tkinter import ttk, messagebox

# ---------------------------------------------------------------
# 1. Тогтмолууд
# ---------------------------------------------------------------
DIGITS = ("0", "1", "2", "3", "4", "5", "6", "7", "8", "9")
OPERATORS = ("+", "−", "×", "÷")
MAX_DIGITS = 16          # нэг тоонд дээд тал нь 16 цифр

# Товчлууруудын хүснэгт: мөрийн дугаар = y, баганын дугаар = x
BUTTON_ROWS = [
    #  x=0     x=1     x=2     x=3
    ["MC",   "MR",   "M+",   "M−"],    # y=4  санах ой
    ["%",    "CE",   "C",    "←"],     # y=5  арилгах
    ["1/x",  "x²",   "√x",   "÷"],     # y=6  функц
    ["7",    "8",    "9",    "×"],     # y=7
    ["4",    "5",    "6",    "−"],     # y=8
    ["1",    "2",    "3",    "+"],     # y=9
    ["±",    "0",    ".",    "="],     # y=10
]
BUTTON_START_Y = 4       # товчнууд y=4 мөрөөс эхэлнэ

# ---------------------------------------------------------------
# 2. Тооны машины төлөв (global хувьсагчид - 13-р долоо хоног)
# ---------------------------------------------------------------
current_text = "0"        # дэлгэц дээрх тоо (таслалгүй текст)
first_number = None       # эхний тоо
operator = None           # сонгосон үйлдэл (+ − × ÷)
new_input = True          # дараагийн цифр шинэ тоо эхлүүлэх эсэх
waiting_operand = False   # үйлдлийн дараа 2 дахь тоог хүлээж байгаа эсэх
last_result = None        # сүүлийн үр дүн (бүрэн нарийвчлалтай)
memory = 0.0              # санах ой (M)
history = []              # тооцооны түүх


# ---------------------------------------------------------------
# 3. Туслах функцүүд
# ---------------------------------------------------------------
def format_number(value):
    """Тоог Combobox-д сонгосон нарийвчлалаар текст болгоно (14-р долоо хоног)."""
    choice = precision_box.get()
    if choice == "Автомат":
        if value == int(value) and abs(value) < 1e15:
            text = str(int(value))            # 5.0 -> "5"
        else:
            text = f"{value:.12g}"            # 0.1+0.2 -> "0.3"
    else:
        text = f"{value:.{int(choice)}f}"     # "2" -> 3.14
    if text.startswith("-") and float(text) == 0:
        text = text[1:]                       # "-0" -> "0"
    return text


def with_commas(text):
    """Мянгатын таслал нэмнэ: 1234567 -> 1,234,567 (15-р долоо хоног, IntVar)."""
    if comma_var.get() == 0 or "e" in text:
        return text
    sign = ""
    if text.startswith("-"):
        sign = "-"
        text = text[1:]
    if "." in text:
        whole, frac = text.split(".", 1)
        return sign + f"{int(whole):,}." + frac
    return sign + f"{int(text):,}"


def show():
    """Дэлгэцийг шинэчилнэ (StringVar - 12-р долоо хоног)."""
    display_var.set(with_commas(current_text))


def refresh(*args):
    """trace_add-аас дуудагдана: таслал асаах/унтраахад дэлгэцийг шууд шинэчилнэ."""
    show()


def current_value():
    """Дэлгэц дээрх тоог float болгож буцаана."""
    if last_result is not None:
        return last_result
    return float(current_text)


def set_result(value):
    """Үр дүнг шалгаад дэлгэцэнд гаргана. Алдаатай бол False буцаана."""
    global current_text, last_result, new_input
    if math.isinf(value) or math.isnan(value):
        messagebox.showerror("Алдаа", "Тоо хэт их байна!")
        return False
    last_result = value
    current_text = format_number(value)
    new_input = True
    show()
    return True


def calculate(a, op, b):
    """Хоёр тоон дээр үйлдэл хийнэ. Тэгд хуваавал None буцаана."""
    if op == "+":
        return a + b
    if op == "−":
        return a - b
    if op == "×":
        return a * b
    if op == "÷":
        if b == 0:
            messagebox.showwarning("Анхаар", "Тэгд хуваах боломжгүй!")
            return None
        return a / b
    return None


def update_memory_buttons():
    """Санах ой хоосон бол MC, MR товчийг идэвхгүй болгоно (state - 13-р долоо хоног)."""
    if memory != 0:
        state = "normal"
        memory_label.config(text="M")
    else:
        state = "disabled"
        memory_label.config(text="")
    buttons["MC"].config(state=state)
    buttons["MR"].config(state=state)


def update_history(*args):
    """Түүхийг харуулах / нуух (BooleanVar + trace_add - 15-р долоо хоног)."""
    if history_var.get():
        if history:
            history_label.config(text="\n".join(history))
        else:
            history_label.config(text="Түүх хоосон байна.")
    else:
        history_label.config(text="")


def add_history(line):
    """Түүхэнд мөр нэмнэ (сүүлийн 5-ыг хадгална)."""
    history.append(line)
    if len(history) > 5:
        history.pop(0)
    update_history()
    clear_history_button.config(state="normal")


# ---------------------------------------------------------------
# 4. Товчлуурын үйлдлүүд
# ---------------------------------------------------------------
def press_digit(d):
    """0-9 цифр."""
    global current_text, new_input, last_result, waiting_operand
    if new_input:
        if operator is None:
            expr_label.config(text="")        # шинэ тооцоо эхэллээ
        current_text = d
        new_input = False
        last_result = None
    else:
        digit_count = len(current_text.replace("-", "").replace(".", ""))
        if digit_count >= MAX_DIGITS:
            return
        if current_text == "0":
            current_text = d
        elif current_text == "-0":
            current_text = "-" + d
        else:
            current_text += d
    waiting_operand = False
    show()


def press_dot():
    """Аравтын цэг."""
    global current_text, new_input, last_result, waiting_operand
    if new_input:
        if operator is None:
            expr_label.config(text="")
        current_text = "0."
        new_input = False
        last_result = None
    elif "." not in current_text:
        current_text += "."
    waiting_operand = False
    show()


def press_operator(op):
    """+ − × ÷ товч."""
    global first_number, operator, new_input, waiting_operand
    value = current_value()
    # 5 + 3 × гэвэл эхлээд 5 + 3 = 8-ыг бодно
    if operator is not None and not waiting_operand:
        result = calculate(first_number, operator, value)
        if result is None or not set_result(result):
            return
        value = result
    first_number = value
    operator = op
    new_input = True
    waiting_operand = True
    expr_label.config(text=f"{format_number(first_number)} {op}")


def press_equal():
    """= товч."""
    global operator, first_number, waiting_operand
    if operator is None:
        return
    second = current_value()
    result = calculate(first_number, operator, second)
    if result is None:
        return
    expression = f"{format_number(first_number)} {operator} {format_number(second)} ="
    if set_result(result):
        expr_label.config(text=expression)
        add_history(f"{expression} {current_text}")
        operator = None
        first_number = None
        waiting_operand = False


def clear_all():
    """C - бүгдийг арилгана."""
    global current_text, first_number, operator, new_input, waiting_operand, last_result
    current_text = "0"
    first_number = None
    operator = None
    new_input = True
    waiting_operand = False
    last_result = None
    expr_label.config(text="")
    show()


def clear_entry():
    """CE - зөвхөн одоогийн тоог арилгана."""
    global current_text, new_input, waiting_operand, last_result
    current_text = "0"
    new_input = True
    waiting_operand = False
    last_result = None
    show()


def backspace():
    """← - сүүлийн цифрийг устгана."""
    global current_text
    if new_input:              # үр дүнг устгахгүй
        return
    current_text = current_text[:-1]
    if current_text in ("", "-"):
        current_text = "0"
    show()


def negate():
    """± - тэмдгийг солино."""
    global current_text, last_result
    if last_result is not None:
        last_result = -last_result
        current_text = format_number(last_result)
    elif current_text.startswith("-"):
        current_text = current_text[1:]
    elif current_text != "0":
        current_text = "-" + current_text
    show()


def percent():
    """% - 200 + 10 % = 220,  50 × 10 % = 5."""
    global waiting_operand
    value = current_value()
    if operator in ("+", "−") and first_number is not None:
        result = first_number * value / 100
    else:
        result = value / 100
    if set_result(result):
        waiting_operand = False


def unary(name):
    """1/x, x², √x - нэг тоон дээрх функц."""
    global waiting_operand
    value = current_value()
    if name == "1/x":
        if value == 0:
            messagebox.showwarning("Анхаар", "Тэгд хуваах боломжгүй!")
            return
        result = 1 / value
    elif name == "x²":
        result = value * value
    else:  # √x
        if value < 0:
            messagebox.showwarning("Анхаар", "Сөрөг тооноос квадрат язгуур гарахгүй!")
            return
        result = math.sqrt(value)
    if set_result(result):
        waiting_operand = False


def memory_action(name):
    """MC, MR, M+, M− - санах ой."""
    global memory, new_input, waiting_operand
    if name == "MC":
        memory = 0.0
    elif name == "MR":
        if set_result(memory):
            waiting_operand = False
    elif name == "M+":
        memory += current_value()
        new_input = True
    elif name == "M−":
        memory -= current_value()
        new_input = True
    update_memory_buttons()


def on_button(t):
    """Бүх товч энэ нэг функцийг дуудна (lambda t=text - 13-р долоо хоног)."""
    if t in DIGITS:
        press_digit(t)
    elif t == ".":
        press_dot()
    elif t in OPERATORS:
        press_operator(t)
    elif t == "=":
        press_equal()
    elif t == "C":
        clear_all()
    elif t == "CE":
        clear_entry()
    elif t == "←":
        backspace()
    elif t == "±":
        negate()
    elif t == "%":
        percent()
    elif t in ("1/x", "x²", "√x"):
        unary(t)
    elif t in ("MC", "MR", "M+", "M−"):
        memory_action(t)


def clear_history():
    """Түүхийг устгахын өмнө askyesno-оор асууна (13-р долоо хоног)."""
    if not history:
        return
    if messagebox.askyesno("Баталгаажуулах", "Түүхийг устгах уу?"):
        history.clear()
        update_history()
        clear_history_button.config(state="disabled")


def on_precision(event):
    """Combobox-оос нарийвчлал сонгоход дуудагдана (<<ComboboxSelected>>)."""
    global current_text
    if last_result is not None:
        current_text = format_number(last_result)
        show()


# ---------------------------------------------------------------
# 5. Гарын товчлуурууд (bind - 12-р долоо хоног; event параметр заавал)
# ---------------------------------------------------------------
def on_key(event):
    ch = event.char
    if ch in DIGITS:
        press_digit(ch)
    elif ch in (".", ","):
        press_dot()
    elif ch == "+":
        press_operator("+")
    elif ch == "-":
        press_operator("−")
    elif ch == "*":
        press_operator("×")
    elif ch == "/":
        press_operator("÷")
    elif ch == "%":
        percent()
    elif ch == "=":
        press_equal()


def on_enter(event):
    press_equal()


def on_backspace(event):
    backspace()


def on_escape(event):
    clear_all()


def on_delete(event):
    clear_entry()


def get_colors(t):
    """Товчны төрлөөс хамаарч (bg, activebackground, fg) өнгө буцаана."""
    if t == "=":
        return "#2E86AB", "#1F3864", "white"
    if t in OPERATORS:
        return "#F39C12", "#D68910", "white"
    if t in ("C", "CE", "←"):
        return "#E74C3C", "#C0392B", "white"
    if t in ("%", "1/x", "x²", "√x"):
        return "#D5D8DC", "#BFC4C9", "black"
    if t in ("MC", "MR", "M+", "M−"):
        return "#ECF0F1", "#D0D3D4", "black"
    return "white", "#E5E7E9", "black"       # цифр, цэг, ±


# ---------------------------------------------------------------
# 6. Цонх (Tk) - 12-р долоо хоног
# ---------------------------------------------------------------
root = tk.Tk()
root.title("Тооны машин")
root.resizable(False, False)
root.configure(padx=10, pady=10)

# Хяналтын хувьсагчид Tk()-ийн ДАРАА үүснэ (15-р долоо хоног)
display_var = tk.StringVar(value="0")
comma_var = tk.IntVar(value=0)            # onvalue=1, offvalue=0
history_var = tk.BooleanVar(value=True)

# --- y=0: Нарийвчлал (Combobox - 14-р долоо хоног) ---
tk.Label(root, text="Нарийвчлал:", font=("Arial", 11)).grid(
    row=0, column=0, columnspan=2, sticky="w", pady=2)
precision_box = ttk.Combobox(
    root,
    values=["Автомат", "0", "2", "4", "6", "8"],
    state="readonly",
    width=10,
)
precision_box.current(0)
precision_box.grid(row=0, column=2, columnspan=2, sticky="ew", pady=2)
precision_box.bind("<<ComboboxSelected>>", on_precision)

# --- y=1: Checkbutton-ууд (15-р долоо хоног) ---
tk.Checkbutton(
    root, text="Мянгатын таслал", variable=comma_var,
    onvalue=1, offvalue=0, font=("Arial", 10),
).grid(row=1, column=0, columnspan=2, sticky="w")
tk.Checkbutton(
    root, text="Түүх харуулах", variable=history_var, font=("Arial", 10),
).grid(row=1, column=2, columnspan=2, sticky="w")

comma_var.trace_add("write", refresh)
history_var.trace_add("write", update_history)

# --- y=2: санах ойн тэмдэг (x=0) ба илэрхийлэл (x=1..3) ---
memory_label = tk.Label(root, text="", font=("Arial", 11, "bold"), fg="#2E86AB")
memory_label.grid(row=2, column=0, sticky="w")
expr_label = tk.Label(root, text="", font=("Arial", 12), fg="gray")
expr_label.grid(row=2, column=1, columnspan=3, sticky="e")

# --- y=3: дэлгэц (Entry + StringVar - 12-р долоо хоног) ---
display = tk.Entry(
    root,
    textvariable=display_var,
    font=("Arial", 26),
    justify="right",
    state="readonly",
    readonlybackground="white",
    width=1,                 # өргөнийг товчнууд тодорхойлно (sticky="ew")
    bd=3,
    relief="sunken",
)
display.grid(row=3, column=0, columnspan=4, sticky="ew", pady=(0, 8), ipady=6)

# --- y=4..10: БҮХ товчлуур (x = багана, y = мөр) ---
buttons = {}
for row_index, row in enumerate(BUTTON_ROWS):
    y = BUTTON_START_Y + row_index
    for x, text in enumerate(row):
        bg, active_bg, fg = get_colors(text)
        if text in ("MC", "MR", "M+", "M−"):
            font, height = ("Arial", 11), 1
        else:
            font, height = ("Arial", 15, "bold"), 2
        btn = tk.Button(
            root,
            text=text,
            font=font,
            width=5,
            height=height,
            bg=bg,
            fg=fg,
            activebackground=active_bg,
            activeforeground=fg,
            command=lambda t=text: on_button(t),   # t=text: сүүлчийн утга авахаас сэргийлнэ
        )
        btn.grid(row=y, column=x, padx=2, pady=2, sticky="nsew")
        buttons[text] = btn

# --- y=11: түүхийн гарчиг ба арилгах товч ---
tk.Label(root, text="Түүх:", font=("Arial", 10, "bold")).grid(
    row=11, column=0, columnspan=2, sticky="w", pady=(8, 0))
clear_history_button = tk.Button(
    root, text="Түүх арилгах", font=("Arial", 9),
    command=clear_history, state="disabled",
)
clear_history_button.grid(row=11, column=2, columnspan=2, sticky="e", pady=(8, 0))

# --- y=12: түүх ---
history_label = tk.Label(
    root, text="", font=("Arial", 10), fg="#555555",
    justify="left", anchor="nw", height=5, width=1, wraplength=320,
)
history_label.grid(row=12, column=0, columnspan=4, sticky="ew")

# --- Гарын товч холбох ---
root.bind("<Key>", on_key)
root.bind("<Return>", on_enter)
root.bind("<KP_Enter>", on_enter)
root.bind("<BackSpace>", on_backspace)
root.bind("<Escape>", on_escape)
root.bind("<Delete>", on_delete)

update_memory_buttons()
update_history()
show()
root.focus_set()

root.mainloop()       # хамгийн сүүлийн мөр байх ёстой

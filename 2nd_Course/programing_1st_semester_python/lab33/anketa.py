import tkinter as tk
from tkinter import ttk, messagebox

root = tk.Tk()
root.title("Назарук, ЛР 3.4, завдання 1")
root.geometry("360x700")
root.resizable(False, False)
root.configure(bg="#20242D")

icon = tk.PhotoImage(width=32, height=32)
icon.put("#20242D", to=(0, 0, 32, 32))
icon.put("#FF5555", to=(6, 5, 26, 27))
icon.put("#FFFFFF", to=(10, 9, 22, 11))
icon.put("#FFFFFF", to=(10, 14, 22, 16))
icon.put("#FFFFFF", to=(10, 19, 19, 21))
root.iconphoto(True, icon)

BG = "#20242D"
PANEL = "#2B303B"
ACCENT = "#FF5555"
FG = "#F1F1F1"

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Custom.TButton",
    font=("Segoe UI", 10),
    background=PANEL,
    foreground=FG,
    padding=6,
    borderwidth=0
)

style.map(
    "Custom.TButton",
    background=[("active", ACCENT)],
    foreground=[("active", "white")]
)

style.configure(
    "Custom.TRadiobutton",
    background=BG,
    foreground=FG,
    font=("Segoe UI", 10)
)

style.map(
    "Custom.TRadiobutton",
    background=[("active", BG)],
    foreground=[("active", ACCENT)]
)

style.configure(
    "Custom.TCheckbutton",
    background=BG,
    foreground=FG,
    font=("Segoe UI", 10)
)

style.map(
    "Custom.TCheckbutton",
    background=[("active", BG)],
    foreground=[("active", ACCENT)]
)

title = tk.Label(
    root,
    text="АНКЕТА",
    font=("Segoe UI", 17, "bold"),
    bg=BG,
    fg=ACCENT,
    pady=5
)
title.pack()

name_label = tk.Label(
    root,
    text="Введіть ваше ім'я",
    font=("Segoe UI", 10),
    bg=BG,
    fg=FG
)
name_label.pack(pady=(3, 1))

name_entry = tk.Entry(
    root,
    font=("Segoe UI", 11),
    bg=PANEL,
    fg=FG,
    insertbackground=FG,
    relief="flat",
    width=27
)
name_entry.pack(ipady=4)
name_entry.insert(0, "Максим")

surname_label = tk.Label(
    root,
    text="Введіть ваше прізвище",
    font=("Segoe UI", 10),
    bg=BG,
    fg=FG
)
surname_label.pack(pady=(6, 1))

surname_entry = tk.Entry(
    root,
    font=("Segoe UI", 11),
    bg=PANEL,
    fg=FG,
    insertbackground=FG,
    relief="flat",
    width=27
)
surname_entry.pack(ipady=4)
surname_entry.insert(0, "Назарук")

number = tk.IntVar(value=10)

radio_buttons = []

for i in range(1, 12):
    radio = ttk.Radiobutton(
        root,
        text=str(i),
        variable=number,
        value=i,
        style="Custom.TRadiobutton"
    )
    radio_buttons.append(radio)

for radio in radio_buttons:
    radio.pack(anchor="center", pady=0)

male = tk.BooleanVar(value=True)
female = tk.BooleanVar(value=False)

male_check = ttk.Checkbutton(
    root,
    text="Чол",
    variable=male,
    style="Custom.TCheckbutton"
)
male_check.pack(pady=(4, 0))

female_check = ttk.Checkbutton(
    root,
    text="Жін",
    variable=female,
    style="Custom.TCheckbutton"
)
female_check.pack(pady=0)

def highlight():
    title.config(bg=ACCENT, fg="white")

def default():
    title.config(bg=BG, fg=ACCENT)

highlight_button = ttk.Button(
    root,
    text="Підсвітити заголовок",
    command=highlight,
    style="Custom.TButton"
)
highlight_button.pack(pady=(6, 2))

default_button = ttk.Button(
    root,
    text="За замовчуванням",
    command=default,
    style="Custom.TButton"
)
default_button.pack(pady=2)

note_label = tk.Label(
    root,
    text="ПРИМІТКА",
    font=("Segoe UI", 10, "bold"),
    bg=BG,
    fg=ACCENT
)
note_label.pack(pady=(5, 2))

note = tk.Text(
    root,
    height=4,
    width=37,
    font=("Segoe UI", 10),
    bg=PANEL,
    fg=FG,
    insertbackground=FG,
    padx=7,
    pady=5
)
note.pack(padx=12, fill="x")

note.insert(
    "1.0",
    "Максим\n"
    "Назарук\n"
    "Хлопець\n"
    "Навчається на другому курсі"
)

def show_data():
    gender = "Не вказано"

    if male.get() and not female.get():
        gender = "Чол"
    elif female.get() and not male.get():
        gender = "Жін"
    elif male.get() and female.get():
        gender = "Чол і Жін"

    messagebox.showinfo(
        "Дані анкети",
        f"Ім'я: {name_entry.get()}\n"
        f"Прізвище: {surname_entry.get()}\n"
        f"Число: {number.get()}\n"
        f"Стать: {gender}\n\n"
        f"Примітка:\n{note.get('1.0', 'end-1c')}"
    )
    with open("info.txt", "w") as file:
        file.write(note.get("1.0", "end"))

data_button = ttk.Button(
    root,
    text="Дані",
    command=show_data,
    style="Custom.TButton"
)
data_button.pack(pady=7)

root.mainloop()

from tkinter import *
from tkinter import ttk, messagebox

root = Tk()
root.title('Назарук, ЛР 3.4, завдання 1')
root.geometry('650x850')
root.minsize(600, 500)

BG = '#171616'
PANEL = '#232020'
ACCENT = '#FF5555'
FG = '#F1F1F1'
MUTED = '#B8BEC9'
root.configure(bg=BG)

icon = PhotoImage(width=32, height=32)
icon.put(BG, to=(0, 0, 32, 32))
icon.put(ACCENT, to=(6, 5, 26, 27))
icon.put('white', to=(10, 9, 22, 11))
icon.put('white', to=(10, 14, 22, 16))
icon.put('white', to=(10, 19, 19, 21))
root.iconphoto(True, icon)

# Оформлення
style = ttk.Style()
style.theme_use('clam')
style.configure('TFrame', background=PANEL)
style.configure('Page.TFrame', background=BG)
style.configure('TLabel', background=PANEL, foreground=FG, font=('Arial', 11))
style.configure('Title.TLabel', background=BG, foreground=ACCENT, font=('Arial', 20, 'bold'))
style.configure('Subtitle.TLabel', background=BG, foreground=MUTED, font=('Arial', 10))
style.configure('Question.TLabel', foreground=ACCENT, font=('Arial', 11, 'bold'))
style.configure('Warning.TLabel', background=BG, foreground=ACCENT, font=('Arial', 10, 'bold'))
style.configure('TRadiobutton', background=PANEL, foreground=FG, font=('Arial', 11))
style.configure('TCheckbutton', background=PANEL, foreground=FG, font=('Arial', 11))
for name in ['TRadiobutton', 'TCheckbutton']:
    style.map(name, background=[('active', PANEL)], foreground=[('active', ACCENT)])
style.configure('TEntry', fieldbackground=BG, foreground=FG, insertcolor=FG, padding=6, font=('Arial', 11))
style.configure('TButton', background=PANEL, foreground=FG, font=('Arial', 11, 'bold'), padding=10)
style.map('TButton', background=[('active', ACCENT)], foreground=[('active', 'white')])
style.configure('Vertical.TScrollbar', background=PANEL, troughcolor=BG, arrowcolor=FG)

# Заголовок та дані користувача
ttk.Label(root, text='ТЕСТ З TKINTER', style='Title.TLabel').pack(pady=(16, 4))
ttk.Label(root, text='10 запитань • Віджети та їхні властивості', style='Subtitle.TLabel').pack(pady=(0, 12))

identity = ttk.Frame(root, padding=12)
identity.pack(fill=X, padx=14, pady=(0, 8))
identity.columnconfigure(1, weight=1)
ttk.Label(identity, text='Прізвище:').grid(row=0, column=0, sticky=W, padx=(0, 12), pady=4)
surname_entry = ttk.Entry(identity, font=('Arial', 11))
surname_entry.grid(row=0, column=1, sticky=EW, pady=4)
ttk.Label(identity, text='Група:').grid(row=1, column=0, sticky=W, pady=4)
group_entry = ttk.Entry(identity, font=('Arial', 11))
group_entry.grid(row=1, column=1, sticky=EW, pady=4)

errmsg = StringVar()
ttk.Label(root, textvariable=errmsg, style='Warning.TLabel', wraplength=550).pack(fill=X, padx=14)

# Прокручування: Text + Scrollbar, як у лекції
container = ttk.Frame(root, style='Page.TFrame')
container.pack(fill=BOTH, expand=True, padx=14, pady=8)
editor = Text(container, wrap='none', bg=BG, fg=FG, borderwidth=0,
              highlightthickness=0, cursor='arrow', width=1, height=1)
scrollbar = ttk.Scrollbar(container, orient='vertical', command=editor.yview)
editor['yscrollcommand'] = scrollbar.set
scrollbar.pack(side=RIGHT, fill=Y)
editor.pack(side=LEFT, fill=BOTH, expand=True)

# Створення блоків питань усередині Text
sections = []

def resize_sections(event):
    # 6 пікселів — зовнішні відступи, 2 — внутрішні відступи Text.
    for section in sections:
        section.columnconfigure(0, minsize=max(1, event.width - 8))

editor.bind('<Configure>', resize_sections)

# window_create додає віджет у текстове поле.
def create_section(title, hint):
    section = ttk.Frame(editor)
    section.columnconfigure(0, weight=1)
    frame = ttk.Frame(section, padding=12)
    frame.grid(row=0, column=0, sticky=EW)
    sections.append(section)
    ttk.Label(frame, text=title, style='Question.TLabel', wraplength=500).pack(anchor=W, pady=(0, 5))
    ttk.Label(frame, text=hint, foreground=MUTED, font=('Arial', 9)).pack(anchor=W, pady=(0, 5))
    editor.window_create(END, window=section, padx=3, pady=4)
    editor.insert(END, '\n')
    return frame

# Radiobutton: одна змінна на групу перемикачів
q1 = IntVar(value=0)
q2 = IntVar(value=0)
q5 = IntVar(value=0)
q8 = IntVar(value=0)

# Checkbutton: окрема змінна для кожного прапорця
q3 = [IntVar(value=0) for i in range(4)]
q6 = [IntVar(value=0) for i in range(4)]
q9 = [IntVar(value=0) for i in range(4)]

position = {'anchor': W, 'pady': 3, 'padx': 4}

frame = create_section('1. Який віджет виводить статичний текст?', 'Одна правильна відповідь')
for value, text in enumerate(['Label', 'Entry', 'Scrollbar', 'Frame'], 1):
    ttk.Radiobutton(frame, text=text, variable=q1, value=value).pack(**position)

frame = create_section('2. Для чого використовується Frame?', 'Одна правильна відповідь')
for value, text in enumerate(['Для введення тексту', 'Для групування віджетів', 'Для прокручування', 'Для вибору відповіді'], 1):
    ttk.Radiobutton(frame, text=text, variable=q2, value=value).pack(**position)

frame = create_section('3. Які віджети призначені для введення тексту?', 'Декілька правильних відповідей')
for i, text in enumerate(['Entry', 'Text', 'Label', 'Scrollbar']):
    ttk.Checkbutton(frame, text=text, variable=q3[i], onvalue=1, offvalue=0).pack(**position)

# Валідація Entry за прикладом із лекції
# Дозволяємо латинські літери та підкреслення; порожній рядок потрібен для очищення.
def is_valid(newval):
    result = re.fullmatch(r'[a-zA-Z_]*', newval) is not None
    if not result:
        errmsg.set('У текстових відповідях використовуйте латинські літери або _.')
    else:
        errmsg.set('')
    return result

check = (root.register(is_valid), '%P')

frame = create_section('4. Який метод Entry повертає введений текст?', 'Введіть назву методу без дужок')
entry4 = ttk.Entry(frame, validate='key', validatecommand=check, width=35)
entry4.pack(anchor=W, pady=5)

frame = create_section('5. Який параметр Radiobutton задає його значення?', 'Одна правильна відповідь')
for value, text in enumerate(['text', 'command', 'value', 'padding'], 1):
    ttk.Radiobutton(frame, text=text, variable=q5, value=value).pack(**position)

frame = create_section('6. Які методи Text змінюють його вміст?', 'Декілька правильних відповідей')
for i, text in enumerate(['insert()', 'delete()', 'replace()', 'get()']):
    ttk.Checkbutton(frame, text=text, variable=q6[i], onvalue=1, offvalue=0).pack(**position)

frame = create_section('7. Який параметр Scrollbar визначає напрямок прокручування?', 'Введіть назву параметра')
entry7 = ttk.Entry(frame, validate='key', validatecommand=check, width=35)
entry7.pack(anchor=W, pady=5)

frame = create_section('8. Який віджет дозволяє вибрати кілька незалежних варіантів?', 'Одна правильна відповідь')
for value, text in enumerate(['Radiobutton', 'Label', 'Checkbutton', 'Frame'], 1):
    ttk.Radiobutton(frame, text=text, variable=q8, value=value).pack(**position)

frame = create_section('9. Які значення може приймати параметр wrap віджета Text?', 'Декілька правильних відповідей')
for i, text in enumerate(['none', 'char', 'word', 'line']):
    ttk.Checkbutton(frame, text=text, variable=q9[i], onvalue=1, offvalue=0).pack(**position)

frame = create_section('10. Яке значення validate перевіряє Entry під час введення?', 'Введіть значення параметра')
entry10 = ttk.Entry(frame, validate='key', validatecommand=check, width=35)
entry10.pack(anchor=W, pady=5)

# Забороняємо редагування самого Text, але вкладені віджети працюють.
editor['state'] = DISABLED

# Перевірка та підрахунок результату
def calculate():
    surname = surname_entry.get().strip()
    group = group_entry.get().strip()
    if not surname or not group:
        errmsg.set('Заповніть прізвище та групу!')
        if not surname:
            surname_entry.focus()
        else:
            group_entry.focus()
        return

    errmsg.set('')
    score = 0
    if q1.get() == 1:
        score += 1
    if q2.get() == 2:
        score += 1
    if [v.get() for v in q3] == [1, 1, 0, 0]:
        score += 1
    if entry4.get().strip() == 'get':
        score += 1
    if q5.get() == 3:
        score += 1
    if [v.get() for v in q6] == [1, 1, 1, 0]:
        score += 1
    if entry7.get().strip() == 'orient':
        score += 1
    if q8.get() == 3:
        score += 1
    if [v.get() for v in q9] == [1, 1, 1, 0]:
        score += 1
    if entry10.get().strip() == 'key':
        score += 1

    messagebox.showinfo('Результат тесту',
        f'Користувач: {surname}\nГрупа: {group}\n\n'
        f'Ваш результат: {score} / 10 балів\n'
        f'Правильних відповідей: {score}', parent=root)


def clear_answers():
    for variable in [q1, q2, q5, q8]:
        variable.set(0)
    for variable in q3 + q6 + q9:
        variable.set(0)
    for entry in [entry4, entry7, entry10]:
        entry.delete(0, END)
    errmsg.set('')
    editor.yview_moveto(0)

buttons = ttk.Frame(root, style='Page.TFrame')
buttons.pack(fill=X, padx=14, pady=(0, 8))
ttk.Button(buttons, text='Відправити результат', command=calculate).pack(side=LEFT, fill=X, expand=True, padx=(0, 4))
ttk.Button(buttons, text='Очистити відповіді', command=clear_answers).pack(side=LEFT, fill=X, expand=True, padx=(4, 0))
ttk.Label(root, text='НАЗАРУК МАКСИМ | ЛАБОРАТОРНА 3.4', style='Subtitle.TLabel').pack(pady=(0, 10))

surname_entry.focus()
root.mainloop()


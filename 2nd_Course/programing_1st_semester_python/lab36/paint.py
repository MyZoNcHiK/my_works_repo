import json
import time
from tkinter import *
from tkinter import ttk, messagebox, filedialog, colorchooser
from PIL import Image, ImageDraw, ImageTk, ImageColor

BG = '#171616'
PANEL = '#232020'
ACCENT = '#FF5555'
FG = '#F1F1F1'
MUTED = '#B8BEC9'
PAPER = '#FFFFFF'

root = Tk()
root.title('Назарук — Малювалка')
root.geometry('1100x740')
root.minsize(850, 550)
root.configure(bg=BG)
style = ttk.Style()
style.theme_use('clam')
style.configure('TFrame', background=PANEL)
style.configure('Page.TFrame', background=BG)
style.configure('TLabel', background=PANEL, foreground=FG, font=('Arial', 11))
style.configure('Title.TLabel', foreground=ACCENT, font=('Arial', 22, 'bold'))
style.configure('Muted.TLabel', foreground=MUTED, font=('Arial', 10))
style.configure('TButton', background=PANEL, foreground=FG, padding=7, font=('Arial', 10))
style.map('TButton', background=[('active', ACCENT)], foreground=[('active', BG)])
style.configure('TRadiobutton', background=PANEL, foreground=FG)
style.map('TRadiobutton', background=[('active', PANEL)], foreground=[('active', ACCENT)])
style.configure('TCheckbutton', background=PANEL, foreground=FG)
style.map('TCheckbutton', background=[('active', PANEL)], foreground=[('active', ACCENT)])
style.configure('Horizontal.TScale', background=PANEL, troughcolor=BG)
style.configure('TProgressbar', background=ACCENT, troughcolor=BG, bordercolor=PANEL)

icon = PhotoImage(width=32, height=32)
icon.put(BG, to=(0, 0, 32, 32))
for i in range(5, 25):
    icon.put(ACCENT, to=(i, 29-i, i+4, 33-i))
icon.put(FG, to=(22, 4, 27, 9))
root.iconphoto(True, icon)

# Растрове полотно; історія містить команди малювання, а не фігури.
W, H = 1200, 800
image = Image.new('RGB', (W, H), PAPER)
actions = []
position = 0
saved = []
filepath = ''
playing = paused = False
job = None
replay_index = 0
pending = None
start = last = None
photo = None
preview = None
tool = StringVar(value='pen')
color = StringVar(value=ACCENT)
width = DoubleVar(value=3)
speed = DoubleVar(value=1)
status = StringVar(value='Готово')
filename = StringVar(value='Новий малюнок')
statistics = StringVar()
play_label = StringVar(value='Живий малюнок')
speed_label = StringVar(value='1.0×')
progress = DoubleVar(value=0)
header = ttk.Frame(root, padding=(16,10)); header.pack(fill=X)
ttk.Label(header,text='Малювалка',style='Title.TLabel').pack(side=LEFT)
ttk.Label(header,textvariable=filename,style='Muted.TLabel').pack(side=RIGHT)
bar = ttk.Frame(root,padding=(10,5)); bar.pack(fill=X,pady=(1,8))
footer = ttk.Frame(root,padding=(12,8)); footer.pack(side=BOTTOM,fill=X)
ttk.Label(footer,textvariable=status,style='Muted.TLabel').pack(side=LEFT)
ttk.Label(footer,textvariable=statistics,style='Muted.TLabel').pack(side=RIGHT)
replay_panel = ttk.Frame(root,padding=(12,8)); replay_panel.pack(side=BOTTOM,fill=X,padx=12,pady=(0,8))
body = ttk.Frame(root,style='Page.TFrame'); body.pack(fill=BOTH,expand=True,padx=12,pady=(0,8))
side = ttk.Frame(body,padding=12,width=190); side.pack(side=LEFT,fill=Y,padx=(0,8)); side.pack_propagate(False)
area = ttk.Frame(body); area.pack(side=LEFT,fill=BOTH,expand=True)
area.columnconfigure(0,weight=1); area.rowconfigure(0,weight=1)
canvas = Canvas(area,bg='#393636',highlightthickness=0,cursor='crosshair',scrollregion=(0,0,W,H))
canvas.grid(row=0,column=0,sticky=NSEW)
ys=ttk.Scrollbar(area,orient=VERTICAL,command=canvas.yview); ys.grid(row=0,column=1,sticky=NS)
xs=ttk.Scrollbar(area,orient=HORIZONTAL,command=canvas.xview); xs.grid(row=1,column=0,sticky=EW)
canvas.configure(xscrollcommand=xs.set,yscrollcommand=ys.set)
bitmap=canvas.create_image(0,0,anchor=NW)


def show(img=None):
    global photo
    photo=ImageTk.PhotoImage(image if img is None else img)
    canvas.itemconfigure(bitmap,image=photo)


def update_status():
    name=filepath.rsplit('/',1)[-1] if filepath else 'Новий малюнок'
    filename.set(name+(' *' if actions[:position]!=saved else ''))
    statistics.set(f'{W} × {H} px   |   Дій: {position}')


def apply(img,a):
    kind=a['type']; pts=a.get('points',[]); c=a.get('color',PAPER); w=a.get('width',1)
    d=ImageDraw.Draw(img)
    if kind=='clear': d.rectangle((0,0,W,H),fill=PAPER)
    elif kind=='fill': ImageDraw.floodfill(img,tuple(pts[0]),ImageColor.getrgb(c),thresh=0)
    elif kind in ('pen','eraser','line'):
        for i in range(1,len(pts)): d.line([tuple(pts[i-1]),tuple(pts[i])],fill=c,width=w)
        r=(w-1)/2
        for x,y in pts: d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    else:
        (x,y),(u,v)=pts
        box=(min(x,u),min(y,v),max(x,u),max(y,v))
        if kind=='rectangle': d.rectangle(box,outline=c,width=w)
        elif kind=='oval': d.ellipse(box,outline=c,width=w)
        elif kind=='triangle': d.line([((x+u)//2,y),(u,v),(x,v),((x+u)//2,y)],fill=c,width=w,joint='curve')


def rebuild():
    global image
    image=Image.new('RGB',(W,H),PAPER)
    for a in actions[:position]: apply(image,a)
    show(); update_status()


def commit(a,already=False):
    global position,actions
    actions=actions[:position]+[a]; position+=1
    if not already: apply(image,a)
    show(); update_status()


def editable():
    return not playing and pending is None


def point(e):
    return [max(0,min(W-1,int(canvas.canvasx(e.x)))),max(0,min(H-1,int(canvas.canvasy(e.y))))]


def mouse_down(e):
    global pending,start,last
    if not editable(): return
    if not (0<=canvas.canvasx(e.x)<W and 0<=canvas.canvasy(e.y)<H): return
    start=last=point(e); k=tool.get(); c=PAPER if k=='eraser' else color.get()
    if k=='fill':
        if image.getpixel(tuple(start))!=tuple(root.winfo_rgb(c)[i]//257 for i in range(3)):
            commit({'type':k,'points':[start],'color':c,'width':1})
        return
    pending={'type':k,'points':[start],'color':c,'width':round(width.get())}
    if k in ('pen','eraser'): apply(image,pending); show()


def mouse_move(e):
    global last
    if pending is None: return
    p=point(e)
    if p==last: return
    if pending['type'] in ('pen','eraser'):
        apply(image,{**pending,'points':[last,p]}); pending['points'].append(p); show()
    else:
        pending['points']=[start,p]; temp=image.copy(); apply(temp,pending); show(temp)
    last=p


def mouse_up(e):
    global pending
    if pending is None: return
    mouse_move(e); a=pending; pending=None
    if a['type'] in ('pen','eraser'): commit(a,True)
    elif len(a['points'])==2: commit(a)
    else: show()


canvas.bind('<Button-1>',mouse_down)
canvas.bind('<B1-Motion>',mouse_move)
canvas.bind('<ButtonRelease-1>',mouse_up)


def choose_color():
    if not editable(): return
    c=colorchooser.askcolor(color=color.get(),parent=root)[1]
    if c: color.set(c); swatch.config(bg=c)


def undo():
    global position
    if editable() and position: position-=1; rebuild()


def redo():
    global position
    if editable() and position<len(actions): position+=1; rebuild()


def clear_canvas():
    if editable() and messagebox.askokcancel('Очищення','Очистити все полотно?',parent=root): commit({'type':'clear'})


def save_file(save_as=False):
    global filepath,saved
    if not editable(): return False
    path=filepath if filepath and not save_as else filedialog.asksaveasfilename(parent=root,defaultextension='.json',filetypes=[('Малюнок JSON','*.json')])
    if not path: return False
    while True:
        try:
            with open(path,'w',encoding='utf-8') as f: json.dump({'version':2,'actions':actions[:position]},f,ensure_ascii=False)
            break
        except OSError as e:
            if not messagebox.askretrycancel('Помилка збереження',str(e),parent=root): return False
    filepath=path; saved=actions[:position].copy(); update_status(); status.set('Малюнок та історію збережено'); return True


def confirm_changes():
    if actions[:position]==saved: return True
    a=messagebox.askyesnocancel('Незбережені зміни','Зберегти малюнок?',parent=root)
    return False if a is None else save_file() if a else True


def load_document(data,path):
    global actions,position,saved,filepath
    actions=data; position=len(data); saved=data.copy(); filepath=path; rebuild()


def new_file():
    if editable() and confirm_changes(): load_document([], ''); status.set('Новий малюнок')


def open_file():
    if not editable() or not confirm_changes(): return
    path=filedialog.askopenfilename(parent=root,filetypes=[('Малюнок JSON','*.json')])
    if not path: return
    try:
        with open(path,encoding='utf-8') as f: data=json.load(f)
        if data['version']!=2: raise ValueError('Потрібен файл нового растрового формату (версія 2).')
        aa=data['actions']
        if not isinstance(aa,list): raise ValueError('Некоректна історія')
        test=Image.new('RGB',(W,H),PAPER)
        for a in aa:
            k=a['type']
            if k not in ('pen','eraser','line','rectangle','oval','triangle','fill','clear'): raise ValueError('Невідома дія')
            if k!='clear':
                pts=a['points']; w=a['width']
                if type(w)!=int or not 1<=w<=30 or not pts or any(len(p)!=2 or any(type(v)!=int for v in p) or not (0<=p[0]<W and 0<=p[1]<H) for p in pts): raise ValueError('Некоректні координати або товщина')
                if k=='fill' and len(pts)!=1 or k in ('line','rectangle','oval','triangle') and len(pts)!=2: raise ValueError('Некоректна дія')
                if not isinstance(a['color'],str): raise ValueError('Некоректний колір')
            apply(test,a)
    except (OSError,ValueError,KeyError,TypeError,IndexError) as e:
        messagebox.showerror('Помилка відкриття',str(e),parent=root); return
    load_document(aa,path); status.set('Малюнок відкрито')


def export_file():
    if not editable(): return
    path=filedialog.asksaveasfilename(parent=root,defaultextension='.png',filetypes=[('PNG','*.png')])
    if path:
        try: image.save(path); messagebox.showinfo('Експорт','PNG збережено.',parent=root)
        except OSError as e: messagebox.showerror('Помилка',str(e),parent=root)


frames=[]
replay_image=None

def replay_tick():
    global replay_index,job
    job=None
    if not playing or paused: return
    if replay_index>=len(frames): stop_replay('Відтворення завершено'); return
    a,delay=frames[replay_index]; apply(replay_image,a); show(replay_image)
    replay_index+=1; progress.set(100*replay_index/len(frames))
    job=root.after(max(1,round(delay/speed.get())),replay_tick)


def start_replay():
    global playing,paused,replay_index,replay_image,frames
    if playing:
        if paused: toggle_pause()
        return
    if pending is not None: return
    if not position: messagebox.showinfo('Живий малюнок','Спочатку намалюйте щось.',parent=root); return
    frames=[]
    for a in actions[:position]:
        pts=a.get('points',[])
        if a['type'] in ('pen','eraser') and len(pts)>1:
            frames.extend(({**a,'points':[pts[i-1],pts[i]]},15) for i in range(1,len(pts)))
        else: frames.append((a,150))
    replay_image=Image.new('RGB',(W,H),PAPER); show(replay_image)
    playing=True; paused=False; replay_index=0; progress.set(0); play_label.set('Відтворення'); status.set('Редагування заблоковано'); replay_tick()


def toggle_pause():
    global paused,job
    if not playing: return
    paused=not paused
    if paused:
        if job is not None: root.after_cancel(job); job=None
        pause_button.config(text='Продовжити'); play_label.set('Пауза')
    else:
        pause_button.config(text='Пауза'); play_label.set('Відтворення'); replay_tick()


def stop_replay(text='Відтворення зупинено'):
    global playing,paused,job
    if not playing: return
    if job is not None: root.after_cancel(job); job=None
    playing=paused=False; pause_button.config(text='Пауза'); play_label.set('Живий малюнок'); status.set(text); show()
    progress.set(100 if text=='Відтворення завершено' else 0)


def close_program():
    stop_replay()
    if pending is None and confirm_changes(): root.destroy()


def about_program():
    window = Toplevel(root)
    window.title('Про програму')
    window.geometry('390x340')
    window.resizable(False, False)
    window.configure(bg=PANEL)
    window.transient(root)
    logo = Canvas(window, width=110, height=110, bg=PANEL, highlightthickness=0)
    logo.pack(pady=(15, 5))
    logo.create_line(25, 85, 81, 29, fill=ACCENT, width=20, capstyle=ROUND)
    logo.create_polygon(15, 95, 20, 73, 38, 90, fill=FG)
    logo.create_line(65, 21, 88, 44, fill=FG, width=6)
    ttk.Label(window, text='Малювалка', style='Title.TLabel').pack()
    ttk.Label(window, text='Графічний редактор • Версія 1.0').pack(pady=5)
    ttk.Label(window, text='Розробник: Назарук Максим').pack(pady=4)
    ttk.Label(window, text='Дата розробки: 03.12.2026', style='Muted.TLabel').pack(pady=4)
    ttk.Button(window, text='Закрити', command=window.destroy).pack(pady=14)


for label,command in [('Новий',new_file),('Відкрити',open_file),('Зберегти',save_file),('Скасувати',undo),('Повторити',redo),('Очистити',clear_canvas)]:
    ttk.Button(bar,text=label,command=command).pack(side=LEFT,padx=3)
ttk.Label(side,text='ІНСТРУМЕНТИ',style='Muted.TLabel').pack(anchor="w")
for value,label in [('pen','Пензель'),('eraser','Гумка'),('fill','Заливка'),('line','Лінія'),('rectangle','Прямокутник'),('oval','Овал'),('triangle','Трикутник')]:
    ttk.Radiobutton(side,text=label,value=value,variable=tool).pack(anchor="w",pady=2)
row=ttk.Frame(side); row.pack(fill=X,pady=(14,8))
swatch=Label(row,bg=color.get(),width=3); swatch.pack(side=LEFT,padx=(0,5))
ttk.Button(row,text='Колір',command=choose_color).pack(side=LEFT,fill=X,expand=True)
width_label=StringVar(value='Товщина: 3 px')
ttk.Label(side,textvariable=width_label,style='Muted.TLabel').pack(anchor="w")
brush_preview=Canvas(side,width=150,height=48,bg=BG,highlightthickness=0); brush_preview.pack(fill=X,pady=5)
def width_changed(v):
    w=round(float(v)); width_label.set(f'Товщина: {w} px'); brush_preview.delete('all'); brush_preview.create_line(22,24,128,24,width=w,fill=ACCENT,capstyle=ROUND)
ttk.Scale(side,from_=1,to=30,variable=width,command=width_changed).pack(fill=X)
width_changed(width.get())
ttk.Label(side,text='Заливка: натисніть\nвсередині області.',style='Muted.TLabel',justify=LEFT).pack(anchor="w",pady=14)
# Панель відтворення.
ttk.Label(replay_panel, textvariable=play_label, foreground=ACCENT, font=('Arial', 12, 'bold')).pack(side=LEFT, padx=(0, 12))
ttk.Button(replay_panel, text='Відтворити', command=start_replay).pack(side=LEFT, padx=2)
pause_button = ttk.Button(replay_panel, text='Пауза', command=toggle_pause)
pause_button.pack(side=LEFT, padx=2)
ttk.Button(replay_panel, text='Стоп', command=stop_replay).pack(side=LEFT, padx=2)
ttk.Label(replay_panel, textvariable=speed_label).pack(side=RIGHT, padx=(4, 0))
ttk.Scale(replay_panel, from_=0.25, to=4, variable=speed, length=110, command=lambda v: speed_label.set(f'{float(v):.2f}×')).pack(side=RIGHT)
ttk.Progressbar(replay_panel, variable=progress, maximum=100).pack(side=LEFT, fill=X, expand=True, padx=12)

menu_options=dict(tearoff=0,bg=PANEL,fg=FG,activebackground=ACCENT,activeforeground=BG,font=('Arial',11))
main_menu=Menu(root,**menu_options)
for title,entries in [
 ('Файл',[('Новий',new_file,'Ctrl+N'),('Відкрити...',open_file,'Ctrl+O'),('Зберегти',save_file,'Ctrl+S'),('Зберегти як...',lambda:save_file(True),'Ctrl+Shift+S'),('Експорт PNG...',export_file,''),('Вихід',close_program,'')]),
 ('Редагування',[('Скасувати',undo,'Ctrl+Z'),('Повторити',redo,'Ctrl+Y'),('Очистити полотно',clear_canvas,'')]),
 ('Інструменти',[('Колір...',choose_color,'')]),
 ('Анімація',[('Відтворити',start_replay,''),('Пауза / продовжити',toggle_pause,''),('Зупинити',stop_replay,'')]),
 ('Довідка',[('Про програму',about_program,'')])]:
    menu=Menu(main_menu,**menu_options)
    for label,command,accelerator in entries: menu.add_command(label=label,command=command,accelerator=accelerator)
    main_menu.add_cascade(label=title,menu=menu)
root.config(menu=main_menu)
def shortcut(function):
    def action(event):
        function()
        return 'break'
    return action


for key, function in [('n', new_file), ('o', open_file), ('s', save_file), ('Shift-S', lambda: save_file(True)), ('z', undo), ('y', redo)]:
    root.bind('<Control-'+key+'>', shortcut(function))
root.protocol('WM_DELETE_WINDOW',close_program)
show(); update_status()
root.mainloop()


import sqlite3
import tkinter as tk
from tkinter import ttk
from tkinter.messagebox import askyesno, showerror
import db
from tkinter_icons import MaterialIcon
from tkinter.simpledialog import askstring

SIDEBAR_BG = 'skyblue'
MAIN_BG = 'beige'

# Initialize
db.init()

root = tk.Tk()
root.title('Trello Clone')
root.geometry("1000x600")
current_project = ""

# images / icons
logo_img = tk.PhotoImage(file="logo.png").subsample(10,10)
confirm_logo = MaterialIcon('check', 20)

SMOL_ICON_SIZE = 13
right_logo = MaterialIcon('arrow-right', SMOL_ICON_SIZE)
left_logo = MaterialIcon('arrow-left', SMOL_ICON_SIZE)
delete_logo = MaterialIcon('trash-can-outline', SMOL_ICON_SIZE)
project_delete_logo = MaterialIcon('trash-can-outline', 20, color='red')

# main screen layout
sidebar = tk.Frame(root, width=200, bg=SIDEBAR_BG)
sidebar.pack(side="left", fill='y')
sidebar.pack_propagate(False)

main = tk.Frame(root, bg=MAIN_BG)
main.pack(side="left", fill='both', expand=True)
tk.Label(main, text="Select a project to work on", font=('', 14, 'italic'), bg=MAIN_BG).pack(anchor='center', expand=True)

# sidebar layout
logo = tk.Label(sidebar, image=logo_img, bg=SIDEBAR_BG)
logo.pack(pady=10)

projects = tk.Frame(sidebar, bg=SIDEBAR_BG)
projects.pack(fill='both', expand=True)

tk.Label(projects, text='Projects', font=("", 12, "bold"), bg=SIDEBAR_BG).pack()

new_project = tk.Button(sidebar, text='➕️ Create new project', bg=SIDEBAR_BG, relief='flat', command=lambda: new_project_event())
new_project.pack(fill='x')

# app logic
def new_project_event():
    new_project_input = tk.Frame(projects, bg=SIDEBAR_BG)
    new_project_input.pack(fill='x')
    entry = tk.Entry(new_project_input, bg='white', width=18)
    entry.focus_set()
    entry.bind('<Return>', lambda e:on_confirm_new_project_event(entry.get(), new_project_input))
    entry.grid(row=0, column=0, padx=2, pady=5)

    confirm = tk.Button(
            new_project_input, 
            image=confirm_logo.image, 
            relief='flat', 
            bg=SIDEBAR_BG,
            command=lambda:on_confirm_new_project_event(entry.get(), new_project_input)
            )
    confirm.grid(row=0, column=1)

def on_confirm_new_project_event(name, widget: tk.Frame):
    if name.strip() == '': return

    for w in widget.winfo_children():
        w.destroy()
    widget.destroy()
    try:
        db.create_project(name)
    except sqlite3.IntegrityError:
        showerror('Error', 'Project already exists')
        return

    add_project_to_list(name)

def add_project_to_list(name):
    btn = tk.Button(projects, text=name, command=lambda: switch_project_event(name), bg=SIDEBAR_BG, anchor='w', wraplength=160)
    btn.pack(fill='x', padx=5, pady=2)

def switch_project_event(name):
    global current_project
    current_project = name

    # clear the main area first
    for child in main.winfo_children():
        child.destroy()

    # display the project
    heading_frame = tk.Frame(main, bg=MAIN_BG)
    heading_frame.pack(fill='x')

    heading = tk.Label(
            heading_frame,
            text=name,
            font=('', 20, 'bold'),
            bg=MAIN_BG
            )
    heading.pack(side='left', anchor='w', padx=20, pady=20)

    delete_project = tk.Button(
            heading_frame,
            image=project_delete_logo.image,
            bg=MAIN_BG,
            command=lambda: delete_project_event(name)
    )
    delete_project.pack(side='right', padx=5)

    # build the kanban board
    todo = tk.Frame(main)
    doing = tk.Frame(main)
    done = tk.Frame(main)

    todo.pack(side='left', fill='both', expand=True, padx=5, pady=5)
    doing.pack(side='left', fill='both', expand=True, padx=5, pady=5)
    done.pack(side='left', fill='both', expand=True, padx=5, pady=5)

    build_list_widget(todo, name, 'todo')
    build_list_widget(doing, name, 'doing')
    build_list_widget(done, name, 'done')

def delete_project_event(project_name):
    should_delete = askyesno('Delete project?', f"Are you sure you want to delete the project: {project_name}??")
    if not should_delete: return

    db.delete_project_from_name(project_name)
    # clear main 
    for c in main.winfo_children():
        c.destroy()
    # mewo
    tk.Label(main, text="Select a project to work on", font=('', 14, 'italic'), bg=MAIN_BG).pack(anchor='center', expand=True)

    # also remove the project tab from projects list
    for p in projects.winfo_children():
        if isinstance(p, tk.Button):
            if p.cget('text') == project_name:
                p.destroy()


def new_task_event(project_name, list_name, list_widget):
    task_title = askstring("New task", "Enter task")
    if task_title == None: return   # None, when canceled
    if task_title.strip() == '': return # for empty string or just spaces

    db.create_task(task_title, project_name, list_name)
    
    # now update the tkinter ui to show new task
    # task_widget(list_widget, task_title)
    build_list_widget(list_widget, project_name, list_name)

def build_list_widget(parent: tk.Widget, project_name, list_name):
    # destroy all the children first LOL
    for c in parent.winfo_children():
        c.destroy()

    title = ""
    match list_name:
        case 'todo': title = "To do"
        case 'doing': title = "Doing"
        case 'done': title = 'Done'

    tk.Label(parent, text=title, font=('', 14, 'bold')).pack(pady=4)
    tasks = db.get_project_tasks_from_list(project_name, list_name)

    for task in tasks:
        task_widget(parent, task, project_name)

    new_task = tk.Button(
            parent, 
            text="Create new task",
            command=lambda: new_task_event(project_name, list_name, parent))
    new_task.pack()

def task_widget(parent, task, project_name):
    t = tk.Frame(parent)
    t.pack(padx=1, pady=1, anchor='w', fill='x')

    check = tk.Checkbutton(t)
    check.pack(side='left')

    title = tk.Label(t, text=task[1], wraplength=180, justify='left')
    title.pack(side='left')

    delete = tk.Button(
            t,
            image=delete_logo.image,
            command=lambda: task_delete_event(task, parent, project_name)
            )
    right_arrow = tk.Button(
            t,
            image=right_logo.image,
            command=lambda: task_right_event(task)
            )
    left_arrow = tk.Button(
            t,
            image=left_logo.image,
            command=lambda: task_left_event(task)
            )
    delete.pack(side='right')
    right_arrow.pack(side='right')
    left_arrow.pack(side='right')

def task_right_event(task):
    # first we figure out what the next list will be
    # todo - doing - done
    next_list = ""
    match task[2]:
        case 'todo': next_list = 'doing'
        case 'doing': next_list = 'done'
        case 'done': return

    db.set_task_list(task[0], next_list)
    # now update the ui as well
    switch_project_event(current_project)

def task_left_event(task):
    # first we figure out what the next list will be
    # todo - doing - done
    next_list = ""
    match task[2]:
        case 'todo': return
        case 'doing': next_list = 'todo'
        case 'done': next_list = 'doing'

    db.set_task_list(task[0], next_list)
    # now update the ui as well
    switch_project_event(current_project)

def task_delete_event(task, parent, project_name):
    db.delete_task(task[0])
    build_list_widget(parent, project_name, task[2])

## Get projects from database
projects_data = db.get_projects()
for project in projects_data:
    add_project_to_list(project[1])

# Cleanup
root.mainloop()
db.cleanup()

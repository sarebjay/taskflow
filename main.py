import tkinter as tk
from tkinter import ttk
import db
from tkinter_icons import MaterialIcon

SIDEBAR_BG = 'skyblue'
MAIN_BG = 'beige'

# Initialize
db.init()

root = tk.Tk()
root.title('Trello Clone')
root.geometry("1000x600")

# images / icons
logo_img = tk.PhotoImage(file="trello.png").subsample(3,3)
confirm_logo = MaterialIcon('check', 20)

# main screen layout
sidebar = tk.Frame(root, width=200, bg='skyblue')
sidebar.pack(side="left", fill='y')
sidebar.pack_propagate(False)

main = tk.Frame(root, bg=MAIN_BG)
main.pack(side="left", fill='both', expand=True)

# sidebar layout
logo = tk.Label(sidebar, image=logo_img, bg=SIDEBAR_BG)
logo.pack()

projects = tk.Frame(sidebar, bg=SIDEBAR_BG)
projects.pack(fill='both', expand=True)

tk.Label(projects, text='Projects', font=("", 12, "bold"), bg=SIDEBAR_BG).pack()

new_project = tk.Button(sidebar, text='➕️ Create new project', bg=SIDEBAR_BG, relief='flat', command=lambda: add_project())
new_project.pack(fill='x')

# app logic
def add_project():
    new_project_input = tk.Frame(projects, bg=SIDEBAR_BG)
    new_project_input.pack(fill='x')
    entry = tk.Entry(new_project_input, bg='white', width=18)
    entry.grid(row=0, column=0, padx=2, pady=5)
    confirm = tk.Button(
            new_project_input, 
            image=confirm_logo.image, 
            relief='flat', 
            bg=SIDEBAR_BG,
            command=lambda:on_confirm_add_project(entry.get(), new_project_input)
            )
    confirm.grid(row=0, column=1)

def on_confirm_add_project(name, widget: tk.Frame):
    if name == '': return

    for w in widget.winfo_children():
        w.destroy()
    widget.destroy()
    print(name)

    btn = tk.Button(projects, text=name, command=lambda: switch_project(name), bg=SIDEBAR_BG)
    btn.pack(fill='x', padx=5, pady=5)

def switch_project(name):
    # clear the main area first
    for child in main.winfo_children():
        child.destroy()

    # display the project
    heading = tk.Label(
            main,
            text=name,
            font=('', 20, 'bold'),
            bg=MAIN_BG
            )
    heading.pack(padx=20, pady=20)
    
# Cleanup
root.mainloop()
db.cleanup()

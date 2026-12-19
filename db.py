import sqlite3

def init():
    global con
    con = sqlite3.connect("appdata.db")

def cleanup():
    con.close()

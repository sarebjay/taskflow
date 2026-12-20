import sqlite3

def init():
    global con
    con = sqlite3.connect("appdata.db")
    global cur
    cur = con.cursor()

    # create tables
    cur.execute(
    '''
    CREATE TABLE IF NOT EXISTS projects (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT UNIQUE NOT NULL
    );
    '''
    )

    cur.execute(
    '''
    CREATE TABLE IF NOT EXISTS tasks (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      title TEXT NOT NULL,
      project_id INTEGER REFERENCES projects(id) NOT NULL,
      list TEXT NOT NULL CHECK (list IN ('todo', 'doing', 'done'))
    );
    '''
    )
    con.commit()

def cleanup():
    con.close()

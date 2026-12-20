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

def get_projects():
    cur.execute(
            '''
            SELECT * FROM projects;
            '''
            )

    results = cur.fetchall()
    return results

def create_project(name: str):
    cur.execute(
            '''
            INSERT INTO projects (name)
            VALUES (?);
            ''',
            (name,)
            )
    con.commit()

def get_project_tasks(project_name: str):
    cur.execute(
            '''
            SELECT t.id, t.title, t.list FROM tasks t
            JOIN projects p ON p.id = t.project_id
            WHERE p.name = ?
            ''',
            (project_name,)
            )
    result = cur.fetchall()
    return result

def create_task(title, project_name, list_name):
    # get project id from project name
    project_id = get_project_id_from_name(project_name)

    # insert the task
    cur.execute(
            '''
            INSERT INTO tasks (title, project_id, list)
            VALUES (?, ?, ?);
            ''',
            (title, project_id, list_name)
            )
    con.commit()

def get_project_tasks_from_list(project_name, list_name):
    cur.execute(
            '''
            SELECT t.id, t.title, t.list FROM tasks t
            JOIN projects p ON p.id = t.project_id
            WHERE p.name = ? AND t.list = ?;
            ''',
            (project_name, list_name)
            )
    result = cur.fetchall()
    return result

def get_task(task_id):
    cur.execute(
            '''
            SELECT * FROM tasks
            WHERE id = ?;
            ''',
            (task_id,)
            )
    result = cur.fetchone()
    return result

def set_task_list(task_id, list_name):
    cur.execute(
            '''
            UPDATE tasks SET list = ?
            WHERE id = ?;
            ''',
            (list_name, task_id)
            )
    con.commit()

def get_project_id_from_name(project_name):
    cur.execute(
            '''
            SELECT * FROM projects
            WHERE name = ?;
            ''',
            (project_name,)
            )
    project_id = cur.fetchone()[0]
    return project_id

def delete_task(task_id):
    cur.execute(
            '''
            DELETE FROM tasks
            WHERE id = ?;
            ''',
            (task_id,)
            )
    con.commit()

def delete_project_from_name(project_name):
    project_id = get_project_id_from_name(project_name)

    cur.execute(
            '''
            DELETE FROM tasks
            WHERE project_id = ?;
            ''',
            (project_id,)
            )

    cur.execute(
            '''
            DELETE FROM projects
            WHERE id = ?;
            ''',
            (project_id,)
            )
    con.commit()

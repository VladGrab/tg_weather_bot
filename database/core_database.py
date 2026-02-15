import sqlite3
from datetime import datetime


def append_to_data_base(message):
    data_base = sqlite3.connect('database.sql')
    cur = data_base.cursor()

    cur.execute('CREATE TABLE IF NOT EXISTS users (id int auto_increment primary_key, name varchar(50), city varchar(50), date varchar(100))')
    data_base.commit()

    cur.close()
    data_base.close()
    user_info(message)

def user_info(message):
    date_obj = datetime.now()
    name = message.from_user.first_name
    city = message.text.strip()
    data_base = sqlite3.connect('database.sql')
    cur = data_base.cursor()

    cur.execute("INSERT INTO users (name, city, date) VALUES ('%s', '%s', '%s')" % (name, city, date_obj.strftime("%d.%m.%Y, %H:%M")))
    data_base.commit()

    cur.close()
    data_base.close()

def open_database():
    data_base = sqlite3.connect('database.sql')
    cur = data_base.cursor()

    cur.execute("SELECT * FROM users")
    users = cur.fetchall()
    info = ''
    for i_elem in users:
        info += f'Name: {i_elem[1]}, city: {i_elem[2]}, date: {i_elem[3]} \n'

    cur.close()
    data_base.close()
    return info






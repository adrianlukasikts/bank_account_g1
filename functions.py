from sqlite3 import Connection
from exceptions import *
from typing import Any

def add(con: Connection, table_name: str, **params):
    con.cursor().execute(
        f"INSERT INTO {table_name}({", ".join(params.keys())}) VALUES ({", ".join(['?'] * len(params))})",
        list(params.values()))

def select(con: Connection, table_name: str, selectors: list[str], **params) -> list[Any]:
    result = con.cursor().execute(
        f'SELECT {",".join(selectors)} FROM {table_name} WHERE {" AND ".join([f"{k} = ?" for k in params])}',
        list(params.values())
    )
    return result.fetchmany()

def select_user(con: Connection, selectors: list[str], **params):
    result = select(con, "users", selectors, **params)
    if not result:
        raise UserDoesNotExist()
    return result[0]

def add_user(con:Connection, name:str, surname:str, email:str, phone_num:str,login:str, password:str):
    try:
        add(con=con, table_name='users', name=name, surname=surname, email=email, phone_num=phone_num)
        user = select_user(con=con, selectors=["id"], email=email)
        add(con=con, table_name="credentials", login=login, password=password, user_id=user[0])
        con.commit()
    except UserAlreadyExists:
        print("Użytkownik już istnieje")
        con.rollback()
    except UserDoesNotExist:
        print("Użytkownik nie istnieje")
        con.rollback()
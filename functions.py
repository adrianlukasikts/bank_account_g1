from sqlite3 import Connection
from exceptions import *
from typing import Any


def add(con: Connection, table_name: str, **params):
    con.cursor().execute(
        f"INSERT INTO {table_name}({", ".join(params.keys())}) VALUES ({", ".join(['?'] * len(params))})",
        list(params.values()))


def select(con: Connection, table_name: str, selectors: list[str] | None = None, **params) -> list[Any]:
    result = con.cursor().execute(
        f'SELECT {"*" if not selectors else ",".join(selectors)} FROM {table_name} WHERE {" AND ".join([f"{k} = ?" for k in params])}',
        list(params.values())
    )
    return result.fetchmany()


def select_user(con: Connection, selectors: list[str], **params):
    result = select(con=con, table_name="users", selectors=selectors, **params)
    if not result:
        raise UserDoesNotExist()
    return result[0]


def check_email(con: Connection, **params):
    result = select(con=con, table_name="users", **params)
    if result:
        raise EmailAlreadyExists()

def check_login(con:Connection, **params):
    result = select(con=con, table_name="credentials", **params)
    if result:
        raise LoginAlreadyExists()


def add_user(con: Connection, name: str, surname: str, email: str, phone_num: str, login: str, password: str):
    try:
        check_login(con=con, login=login)
        check_email(con=con, email=email)
        add(con=con, table_name='users', name=name, surname=surname, email=email, phone_num=phone_num)
        user = select_user(con=con, selectors=["id"], email=email)
        add(con=con, table_name="credentials", login=login, password=password, user_id=user[0])
        con.commit()
    except EmailAlreadyExists:
        print("Podany email jest już zajęty")
        con.rollback()
    except UserDoesNotExist:
        print("Użytkownik nie istnieje")
        con.rollback()
    except LoginAlreadyExists:
        print("Podany login jest już zajęty")
        con.rollback()

import logging

import psycopg

from src.infrastructure.db.entities.user import User

class Repo:
    def __init__(self, connect):
        if connect is None:
            raise ValueError("Переменная окружения TABLE не задана!")
        self.connect = psycopg.connect(connect)

    def isUserExist(self, user: User) -> bool:
        with self.connect.cursor() as cursor:
            logging.info(type(user))
            logging.info(user)
            try:
                cursor.execute("""SELECT tg_id FROM users WHERE tg_id = %s""", (user.tg_id,))
                id = cursor.fetchall()
                if id[0] is None:
                    return False
                return True
            except IndexError:
                return False

    def addUser(self, user: User):
        with self.connect.cursor() as cursor:
            cursor.execute("""INSERT INTO users(tg_id, user_name) VALUES(%s, %s)""", (user.tg_id, user.name))
            self.connect.commit()
            cursor.execute("""SELECT user_id FROM users WHERE tg_id = %s""", (user.tg_id,))
            user_id = cursor.fetchall()
            if user_id[0] is None:
                print("айди пуст")
            with self.connect.cursor() as cursor2:
                cursor2.execute(
                    """INSERT INTO customization(user_id) VALUES(%s)""", (user_id[0])
                )
                self.connect.commit()

    def getTgId(self):
        with self.connect.cursor() as cursor:
            cursor.execute("""SELECT tg_id FROM users""")
            tg_id_all_users = cursor.fetchall()
            list_og_tgid = []
            logging.info(tg_id_all_users)
            for i in tg_id_all_users:
                list_og_tgid.append(i[0])
            logging.info(f"Список всех пользователей: {list_og_tgid}")
            return list_og_tgid

    def getTimerInformation(self, user: User):
        with self.connect.cursor() as cursor:
            cursor.execute("""SELECT user_id FROM users WHERE tg_id = %s""", (user.tg_id,))
            user_id = cursor.fetchall()
            if user_id[0] is None:
                pass
            with self.connect.cursor() as cursor2:
                cursor2.execute(
                    """SELECT timer FROM customization WHERE user_id = %s""",
                    (user_id[0],),
                )

    def changeTimerImformation(self, new_cust: bool, user: User):
        with self.connect.cursor() as cursor:
            cursor.execute("""SELECT user_id FROM users WHERE tg_id = %s""", (user.tg_id,))
            user_id = cursor.fetchall()
            if user_id[0] is None:
                pass
            with self.connect.cursor() as cursor2:
                cursor2.execute(
                    """UPDATE customization SET timer = %s WHERE user_id = %s""",
                    (new_cust, user_id[0][0]),
                )
                self.connect.commit()

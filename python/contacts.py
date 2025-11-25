import sys
import sqlite3
from pathlib import Path
from datetime import datetime


class Contacts:
    def __init__(self, db_path):
        self.db_path = db_path

    def get_connection(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def migrate(self):
        if not self.db_path.exists():
            print("Migrating db")
            connection = self.get_connection()
            cursor = connection.cursor()
            cursor.execute(
                """
                CREATE TABLE contacts(
                  id INTEGER PRIMARY KEY,
                  name TEXT NOT NULL,
                  email TEXT NOT NULL
                )
              """
            )
            connection.commit()

    def find_contact_with_email(self, email):
        connection = self.get_connection()
        cursor = connection.cursor()
        cursor.execute(
            """
            SELECT * FROM contacts
            WHERE email = ?
            """,
            (email,),
        )
        return cursor.fetchone()


    def insert_many_contacts(self, num_contacts):
        print(f"Inserting {num_contacts} contacts ...")
        # TODO - at the end of the call,
        # the database should contain `num_contacts` contacts,
        # from `email-1@domain.tod` to `email-{num_contacts}@domain.tld`,
        # in this order
        print("Done")


def main():
    if len(sys.argv) < 2:
        sys.exit("Not enough arguments")
    num_contacts = int(sys.argv[1])
    db_path = Path("contacts.sqlite3")


    contacts = Contacts(db_path)
    contacts.migrate()

    contacts.insert_many_contacts(num_contacts)

    last_mail = f"email-{num_contacts}@domain.tld"
    print("Looking for email", last_mail)

    start = datetime.now()
    result = contacts.find_contact_with_email(f"email-{num_contacts}@domain.tld")
    end = datetime.now()
    elapsed = end - start
    print(f"find_contact_with_email took {elapsed.total_seconds() * 1000:.0f} ms")
    if not result:
        sys.exit(f"contact with email {last_mail} not found")


if __name__ == "__main__":
    main()

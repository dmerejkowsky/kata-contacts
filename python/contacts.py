import sys
import sqlite3
from pathlib import Path
from datetime import datetime


class Contacts:
    def __init__(self, db_path):
        self.db_path = db_path
        if not db_path.exists():
            print("Migrating db")
            connection = sqlite3.connect(db_path)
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
        self.connection = sqlite3.connect(db_path)
        self.connection.row_factory = sqlite3.Row

    def find_contact_with_email(self, email):
        cursor = self.connection.cursor()
        cursor.execute(
            """
            SELECT * FROM contacts
            WHERE email = ?
            """,
            (email,),
        )
        return cursor.fetchone()

    def get_batches(self, num_contacts):
        current_batch = []
        for i in range(1, num_contacts + 1):
            current_batch.append(((f"name-{i}", f"email-{i}@domain.tld")))
            if i % 1_000 == 0:
                print(i)
                yield current_batch
                current_batch = []
        yield current_batch

    def insert_many_contacts(self, num_contacts):
        print(f"Inserting {num_contacts} contacts ...")
        for batch in self.get_batches(num_contacts):
            self.insert_batch(batch)

    def insert_batch(self, batch):
        query = "INSERT INTO contacts (name, email) VALUES(?, ?)"
        self.connection.executemany(query, batch)


def main():
    if len(sys.argv) < 2:
        sys.exit("Not enough arguments")
    num_contacts = int(sys.argv[1])
    db_path = Path("contacts.sqlite3")

    contacts = Contacts(db_path)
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

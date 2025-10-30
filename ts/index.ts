import sqlite from "node:sqlite";

const migrate = (db: sqlite.DatabaseSync) => {
  console.log("Migrating db ...");
  db.exec(`
        DROP TABLE IF EXISTS contacts;

        CREATE TABLE contacts(
          id INTEGER PRIMARY KEY,
          name TEXT NOT NULL,
          email TEXT NOT NULL
         )
     `);
  console.log("Done migrating db");
};

const insertManyContacts = (db: sqlite.DatabaseSync, numContacts: number) => {
  // TODO
};

type ContactRow = {
  name: string;
};

const queryContact = (
  db: sqlite.DatabaseSync,
  { numContacts }: { numContacts: number }
) => {
  const email = `email-${numContacts}@domain.tld`;
  const statement = db.prepare("SELECT name FROM contacts WHERE email = ?");
  const row = statement.get(email);
  return row as ContactRow | undefined;
};

const main = () => {
  const numContacts = parseInt(process.argv[2], 10);
  const db = new sqlite.DatabaseSync("contacts.sqlite3");
  migrate(db);

  insertManyContacts(db, numContacts);

  const start = Date.now();
  const contact = queryContact(db, { numContacts });
  db.close();
  const end = Date.now();

  if (!contact) {
    console.error("Contact not found");
    process.exit(1);
  }

  const elapsed = end - start;
  console.log(`Query took ${elapsed} milliseconds`);
};

main();

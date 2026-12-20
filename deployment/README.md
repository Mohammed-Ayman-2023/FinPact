# Running FinPact locally

This guide starts FinPact on a clean Windows, macOS or Linux machine, either with Docker (section 0) or locally (sections 1–7).

## 0. Run with Docker

Install Docker Desktop, then from the project root:

```bash
docker compose up --build
```

Open **https://localhost:5000**, accept the certificate warning and log in with `mohammed@finpact.com` / `FinPactDemo1`. The `db` service runs MySQL 8 and loads `src/database/schema.sql` and `seed.sql` the first time. `docker compose down -v` deletes the data so the next start is fresh.

To build only the web image: `docker build -t finpact .`

## 1. Install

- **Python 3.11 or newer** — check with `python --version`
- **MySQL 8** (MySQL Installer on Windows, `brew install mysql` on macOS) or **MariaDB 10.6+**

## 2. Create a MySQL user for FinPact (once)

Open the MySQL shell as root (`mysql -u root -p`) and run:

```sql
CREATE USER 'finpact'@'localhost' IDENTIFIED BY 'finpact_pw';
GRANT ALL PRIVILEGES ON finpact.* TO 'finpact'@'localhost';
FLUSH PRIVILEGES;
```

You may use any user and password; just put the same values in `.env`.

## 3. Get the code and install the packages

```bash
git clone https://github.com/Mohammed-Ayman-2023/FinPact.git
cd FinPact
python -m venv venv
venv\Scripts\activate                 # macOS / Linux: source venv/bin/activate
pip install -r requirements.txt
```

## 4. Configure

```bash
copy .env.example .env                # macOS / Linux: cp .env.example .env
```

Edit `.env`:

| Setting | Meaning |
|---|---|
| `SECRET_KEY` | Any long random text (signs the session and the CSRF tokens) |
| `SQLALCHEMY_DATABASE_URI` | `mysql+pymysql://finpact:finpact_pw@localhost:3306/finpact` |
| `SESSION_TIMEOUT_MINUTES` | 30 (FR-02) |
| `SESSION_COOKIE_SECURE` | `true` when you run with `--cert=adhoc` |

## 5. Create the database

Either let Flask run the SQL files:

```bash
cd src
flask --app "app:create_app('development')" init-db               # schema.sql + seed.sql
```

or use the script in this folder (needs the `mysql` command):
`deployment\setup_db.bat` on Windows, `sh deployment/setup_db.sh` on macOS / Linux.

`init-db` deletes and re-creates all FinPact tables, so run it again any time you want fresh demo data.

## 6. Start the app

```bash
cd src
flask --app "app:create_app('development')" run --cert=adhoc
```

Open **https://127.0.0.1:5000**. The browser warns about the certificate because it is self-signed; choose
"Advanced → Proceed". Log in with `mohammed@finpact.com` / `FinPactDemo1`.

## 7. Run the tests

```bash
pytest                                # from the project root
```

The tests use an in-memory SQLite database, so they do not touch your MySQL data.

## Common problems

| Message | Fix |
|---|---|
| `Access denied for user 'finpact'@'localhost'` | The user or password in `.env` does not match step 2. |
| `Can't connect to MySQL server on 'localhost'` | Start the MySQL service. |
| `Unknown database 'finpact'` | Run `flask --app "app:create_app('development')" init-db`. |
| `Using ad-hoc certificates requires the cryptography library` | `pip install -r requirements.txt` inside the venv. |
| You log in but are sent back to the login page | You opened `http://` instead of `https://`. Use HTTPS, or set `SESSION_COOKIE_SECURE=false`. |
| `Error: Could not locate a Flask application` | Run the command from inside `src/`. |

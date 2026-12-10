# ClimbRisk Week 6

## Setup

Run these commands from `week6-orm/` with Python 3.10+ and a running MySQL 8 server. Change the MySQL username, password, and port as needed.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

(or some other way if you want like from a GUI)
mysql -h 127.0.0.1 -u root -p -e 'CREATE DATABASE climb_risk_week6 CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci'

export DATABASE_URL='mysql+pymysql://root:YOUR_PASSWORD@127.0.0.1:3306/climb_risk_week6'
```


## Migrations

Below is the outout captured by running various alembic commands - 

```
(.venv) srvk@DESKTOP-MA12LF6:~/prj/project/week6-orm$ alembic revision --autogenerate -m "create initial 5 tables"
INFO  [alembic.runtime.migration] Context impl MySQLImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.schemas
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.tables
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.types
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.constraints
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.defaults
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.comments
INFO  [alembic.autogenerate.compare.tables] Detected added table 'companies'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'portfolios'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'assets'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'contracts'
INFO  [alembic.autogenerate.compare.tables] Detected added table 'payouts'
  Generating /home/srvk/prj/project/week6-orm/alembic_migrations/versions/076c752a71c9_create_initial_5_tables.py ...  done
  ```

```
(.venv) srvk@DESKTOP-MA12LF6:~/prj/project/week6-orm$ alembic upgrade head
INFO  [alembic.runtime.migration] Context impl MySQLImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade  -> 076c752a71c9, create initial 5 tables

```

```bash
(.venv) srvk@DESKTOP-MA12LF6:~/prj/project/week6-orm$ alembic revision --autogenerate -m "new column for companies"
INFO  [alembic.runtime.migration] Context impl MySQLImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.schemas
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.tables
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.types
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.constraints
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.defaults
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.comments
INFO  [alembic.autogenerate.compare.tables] Detected added column 'companies.is_active'
  Generating /home/srvk/prj/project/week6-orm/alembic_migrations/versions/3ab070b9857d_new_column_for_companies.py ...  done

(.venv) srvk@DESKTOP-MA12LF6:~/prj/project/week6-orm$ alembic upgrade head
INFO  [alembic.runtime.migration] Context impl MySQLImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade 076c752a71c9 -> 3ab070b9857d, new column for companies

(.venv) srvk@DESKTOP-MA12LF6:~/prj/project/week6-orm$ alembic downgrade -1
INFO  [alembic.runtime.migration] Context impl MySQLImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
INFO  [alembic.runtime.migration] Running downgrade 3ab070b9857d -> 076c752a71c9, new column for companies
```
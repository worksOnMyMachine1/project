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

## N+1 Query Demonstration 

- Lazy Loading (21 SELECT queries): Executes 1 query to fetch all 20 contracts, followed by 20 individual SELECT ... FROM payouts WHERE contract_id = ? queries inside the loop (one per contract, even for contracts with zero payouts).

- Eager Loading with selectinload (2 SELECT queries): Executes 1 query for all 20 contracts and 1 batched SELECT ... FROM payouts WHERE contract_id IN (...) query upfront, eliminating all per-iteration queries.
text

```bash

python n_plus_one.py 
Lazy loading
2026-12-11 05:09:05,691 INFO sqlalchemy.engine.Engine SELECT DATABASE()
2026-12-11 05:09:05,691 INFO sqlalchemy.engine.Engine [raw sql] {}
2026-12-11 05:09:05,692 INFO sqlalchemy.engine.Engine SELECT @@sql_mode
2026-12-11 05:09:05,692 INFO sqlalchemy.engine.Engine [raw sql] {}
2026-12-11 05:09:05,693 INFO sqlalchemy.engine.Engine SELECT @@lower_case_table_names
2026-12-11 05:09:05,693 INFO sqlalchemy.engine.Engine [raw sql] {}
2026-12-11 05:09:05,694 INFO sqlalchemy.engine.Engine BEGIN (implicit)
2026-12-11 05:09:05,708 INFO sqlalchemy.engine.Engine SELECT contracts.contract_id, contracts.asset_id, contracts.contract_code, contracts.start_date, contracts.end_date, contracts.premium, contracts.status, contracts.created_at, contracts.updated_at 
FROM contracts ORDER BY contracts.contract_id
2026-12-11 05:09:05,708 INFO sqlalchemy.engine.Engine [generated in 0.00023s] {}
CR-2026-001:
2026-12-11 05:09:05,715 INFO sqlalchemy.engine.Engine SELECT payouts.payout_id, payouts.contract_id, payouts.payout_date, payouts.amount, payouts.payout_reason, payouts.created_at 
FROM payouts 
WHERE %(param_1)s = payouts.contract_id
2026-12-11 05:09:05,715 INFO sqlalchemy.engine.Engine [generated in 0.00019s] {'param_1': 1}
  2026-12-05: 42000.00
CR-2025-002:
2026-12-11 05:09:05,718 INFO sqlalchemy.engine.Engine SELECT payouts.payout_id, payouts.contract_id, payouts.payout_date, payouts.amount, payouts.payout_reason, payouts.created_at 
FROM payouts 
WHERE %(param_1)s = payouts.contract_id
2026-12-11 05:09:05,718 INFO sqlalchemy.engine.Engine [cached since 0.00308s ago] {'param_1': 2}
  2026-10-16: 65000.00
CR-2026-003:
2026-12-11 05:09:05,719 INFO sqlalchemy.engine.Engine SELECT payouts.payout_id, payouts.contract_id, payouts.payout_date, payouts.amount, payouts.payout_reason, payouts.created_at 
FROM payouts 
WHERE %(param_1)s = payouts.contract_id
2026-12-11 05:09:05,719 INFO sqlalchemy.engine.Engine [cached since 0.004544s ago] {'param_1': 3}
CR-2026-004:
2026-12-11 05:09:05,720 INFO sqlalchemy.engine.Engine SELECT payouts.payout_id, payouts.contract_id, payouts.payout_date, payouts.amount, payouts.payout_reason, payouts.created_at 
FROM payouts 
WHERE %(param_1)s = payouts.contract_id
2026-12-11 05:09:05,720 INFO sqlalchemy.engine.Engine [cached since 0.005458s ago] {'param_1': 4}
  2026-12-08: 18500.00
CR-2025-005:
2026-12-11 05:09:05,721 INFO sqlalchemy.engine.Engine SELECT payouts.payout_id, payouts.contract_id, payouts.payout_date, payouts.amount, payouts.payout_reason, payouts.created_at 
FROM payouts 
WHERE %(param_1)s = payouts.contract_id
2026-12-11 05:09:05,721 INFO sqlalchemy.engine.Engine [cached since 0.006469s ago] {'param_1': 5}
  2026-10-11: 12000.00
CR-2026-006:
2026-12-11 05:09:05,722 INFO sqlalchemy.engine.Engine SELECT payouts.payout_id, payouts.contract_id, payouts.payout_date, payouts.amount, payouts.payout_reason, payouts.created_at 
FROM payouts 
WHERE %(param_1)s = payouts.contract_id
2026-12-11 05:09:05,722 INFO sqlalchemy.engine.Engine [cached since 0.007512s ago] {'param_1': 6}
  2026-12-09: 97000.00
CR-2025-007:
2026-12-11 05:09:05,724 INFO sqlalchemy.engine.Engine SELECT payouts.payout_id, payouts.contract_id, payouts.payout_date, payouts.amount, payouts.payout_reason, payouts.created_at 
FROM payouts 
WHERE %(param_1)s = payouts.contract_id
2026-12-11 05:09:05,724 INFO sqlalchemy.engine.Engine [cached since 0.009302s ago] {'param_1': 7}
  2026-11-15: 22500.00
CR-2026-008:
2026-12-11 05:09:05,725 INFO sqlalchemy.engine.Engine SELECT payouts.payout_id, payouts.contract_id, payouts.payout_date, payouts.amount, payouts.payout_reason, payouts.created_at 
FROM payouts 
WHERE %(param_1)s = payouts.contract_id
2026-12-11 05:09:05,725 INFO sqlalchemy.engine.Engine [cached since 0.01071s ago] {'param_1': 8}
  2026-11-28: 135000.00
CR-2026-009:
2026-12-11 05:09:05,727 INFO sqlalchemy.engine.Engine SELECT payouts.payout_id, payouts.contract_id, payouts.payout_date, payouts.amount, payouts.payout_reason, payouts.created_at 
FROM payouts 
WHERE %(param_1)s = payouts.contract_id
2026-12-11 05:09:05,727 INFO sqlalchemy.engine.Engine [cached since 0.0124s ago] {'param_1': 9}
  2026-12-02: 31000.00
CR-2026-010:
2026-12-11 05:09:05,729 INFO sqlalchemy.engine.Engine SELECT payouts.payout_id, payouts.contract_id, payouts.payout_date, payouts.amount, payouts.payout_reason, payouts.created_at 
FROM payouts 
WHERE %(param_1)s = payouts.contract_id
2026-12-11 05:09:05,729 INFO sqlalchemy.engine.Engine [cached since 0.01414s ago] {'param_1': 10}
CR-2026-011:
2026-12-11 05:09:05,730 INFO sqlalchemy.engine.Engine SELECT payouts.payout_id, payouts.contract_id, payouts.payout_date, payouts.amount, payouts.payout_reason, payouts.created_at 
FROM payouts 
WHERE %(param_1)s = payouts.contract_id
2026-12-11 05:09:05,730 INFO sqlalchemy.engine.Engine [cached since 0.0152s ago] {'param_1': 11}
  2026-11-22: 28500.00
CR-2025-012:
2026-12-11 05:09:05,731 INFO sqlalchemy.engine.Engine SELECT payouts.payout_id, payouts.contract_id, payouts.payout_date, payouts.amount, payouts.payout_reason, payouts.created_at 
FROM payouts 
WHERE %(param_1)s = payouts.contract_id
2026-12-11 05:09:05,731 INFO sqlalchemy.engine.Engine [cached since 0.01633s ago] {'param_1': 12}
  2026-09-21: 14500.00
CR-2026-013:
2026-12-11 05:09:05,732 INFO sqlalchemy.engine.Engine SELECT payouts.payout_id, payouts.contract_id, payouts.payout_date, payouts.amount, payouts.payout_reason, payouts.created_at 
FROM payouts 
WHERE %(param_1)s = payouts.contract_id
2026-12-11 05:09:05,732 INFO sqlalchemy.engine.Engine [cached since 0.0174s ago] {'param_1': 13}
  2026-12-06: 73000.00
CR-2025-014:
2026-12-11 05:09:05,734 INFO sqlalchemy.engine.Engine SELECT payouts.payout_id, payouts.contract_id, payouts.payout_date, payouts.amount, payouts.payout_reason, payouts.created_at 
FROM payouts 
WHERE %(param_1)s = payouts.contract_id
2026-12-11 05:09:05,734 INFO sqlalchemy.engine.Engine [cached since 0.01964s ago] {'param_1': 14}
  2026-11-05: 9000.00
CR-2026-015:
2026-12-11 05:09:05,737 INFO sqlalchemy.engine.Engine SELECT payouts.payout_id, payouts.contract_id, payouts.payout_date, payouts.amount, payouts.payout_reason, payouts.created_at 
FROM payouts 
WHERE %(param_1)s = payouts.contract_id
2026-12-11 05:09:05,737 INFO sqlalchemy.engine.Engine [cached since 0.02273s ago] {'param_1': 15}
  2026-12-03: 26000.00
CR-2025-016:
2026-12-11 05:09:05,739 INFO sqlalchemy.engine.Engine SELECT payouts.payout_id, payouts.contract_id, payouts.payout_date, payouts.amount, payouts.payout_reason, payouts.created_at 
FROM payouts 
WHERE %(param_1)s = payouts.contract_id
2026-12-11 05:09:05,739 INFO sqlalchemy.engine.Engine [cached since 0.02412s ago] {'param_1': 16}
  2026-09-01: 11000.00
CR-2026-017:
2026-12-11 05:09:05,740 INFO sqlalchemy.engine.Engine SELECT payouts.payout_id, payouts.contract_id, payouts.payout_date, payouts.amount, payouts.payout_reason, payouts.created_at 
FROM payouts 
WHERE %(param_1)s = payouts.contract_id
2026-12-11 05:09:05,740 INFO sqlalchemy.engine.Engine [cached since 0.02536s ago] {'param_1': 17}
  2026-12-01: 19500.00
CR-2026-018:
2026-12-11 05:09:05,741 INFO sqlalchemy.engine.Engine SELECT payouts.payout_id, payouts.contract_id, payouts.payout_date, payouts.amount, payouts.payout_reason, payouts.created_at 
FROM payouts 
WHERE %(param_1)s = payouts.contract_id
2026-12-11 05:09:05,741 INFO sqlalchemy.engine.Engine [cached since 0.02647s ago] {'param_1': 18}
CR-2026-019:
2026-12-11 05:09:05,742 INFO sqlalchemy.engine.Engine SELECT payouts.payout_id, payouts.contract_id, payouts.payout_date, payouts.amount, payouts.payout_reason, payouts.created_at 
FROM payouts 
WHERE %(param_1)s = payouts.contract_id
2026-12-11 05:09:05,742 INFO sqlalchemy.engine.Engine [cached since 0.02738s ago] {'param_1': 19}
  2026-12-07: 22000.00
CR-2026-020:
2026-12-11 05:09:05,743 INFO sqlalchemy.engine.Engine SELECT payouts.payout_id, payouts.contract_id, payouts.payout_date, payouts.amount, payouts.payout_reason, payouts.created_at 
FROM payouts 
WHERE %(param_1)s = payouts.contract_id
2026-12-11 05:09:05,743 INFO sqlalchemy.engine.Engine [cached since 0.02851s ago] {'param_1': 20}
2026-12-11 05:09:05,744 INFO sqlalchemy.engine.Engine ROLLBACK

With selectinload
2026-12-11 05:09:05,748 INFO sqlalchemy.engine.Engine BEGIN (implicit)
2026-12-11 05:09:05,749 INFO sqlalchemy.engine.Engine SELECT contracts.contract_id, contracts.asset_id, contracts.contract_code, contracts.start_date, contracts.end_date, contracts.premium, contracts.status, contracts.created_at, contracts.updated_at 
FROM contracts ORDER BY contracts.contract_id
2026-12-11 05:09:05,749 INFO sqlalchemy.engine.Engine [generated in 0.00025s] {}
2026-12-11 05:09:05,752 INFO sqlalchemy.engine.Engine SELECT payouts.contract_id, payouts.payout_id, payouts.payout_date, payouts.amount, payouts.payout_reason, payouts.created_at 
FROM payouts 
WHERE payouts.contract_id IN (%(primary_keys_1)s, %(primary_keys_2)s, %(primary_keys_3)s, %(primary_keys_4)s, %(primary_keys_5)s, %(primary_keys_6)s, %(primary_keys_7)s, %(primary_keys_8)s, %(primary_keys_9)s, %(primary_keys_10)s, %(primary_keys_11)s, %(primary_keys_12)s, %(primary_keys_13)s, %(primary_keys_14)s, %(primary_keys_15)s, %(primary_keys_16)s, %(primary_keys_17)s, %(primary_keys_18)s, %(primary_keys_19)s, %(primary_keys_20)s)
2026-12-11 05:09:05,752 INFO sqlalchemy.engine.Engine [generated in 0.00043s] {'primary_keys_1': 1, 'primary_keys_2': 2, 'primary_keys_3': 3, 'primary_keys_4': 4, 'primary_keys_5': 5, 'primary_keys_6': 6, 'primary_keys_7': 7, 'primary_keys_8': 8, 'primary_keys_9': 9, 'primary_keys_10': 10, 'primary_keys_11': 11, 'primary_keys_12': 12, 'primary_keys_13': 13, 'primary_keys_14': 14, 'primary_keys_15': 15, 'primary_keys_16': 16, 'primary_keys_17': 17, 'primary_keys_18': 18, 'primary_keys_19': 19, 'primary_keys_20': 20}
CR-2026-001:
  2026-12-05: 42000.00
CR-2025-002:
  2026-10-16: 65000.00
CR-2026-003:
CR-2026-004:
  2026-12-08: 18500.00
CR-2025-005:
  2026-10-11: 12000.00
CR-2026-006:
  2026-12-09: 97000.00
CR-2025-007:
  2026-11-15: 22500.00
CR-2026-008:
  2026-11-28: 135000.00
CR-2026-009:
  2026-12-02: 31000.00
CR-2026-010:
CR-2026-011:
  2026-11-22: 28500.00
CR-2025-012:
  2026-09-21: 14500.00
CR-2026-013:
  2026-12-06: 73000.00
CR-2025-014:
  2026-11-05: 9000.00
CR-2026-015:
  2026-12-03: 26000.00
CR-2025-016:
  2026-09-01: 11000.00
CR-2026-017:
  2026-12-01: 19500.00
CR-2026-018:
CR-2026-019:
  2026-12-07: 22000.00
CR-2026-020:
2026-12-11 05:09:05,754 INFO sqlalchemy.engine.Engine ROLLBACK

```



## Seed and run

Feed the week4 data in this new DB (`climb_risk_week6`) that we created for testing and demonstration purposes, and then - 

```bash
python queries.py
python n_plus_one.py
python -m pytest
```

## Week 4 SQL and SQLAlchemy output

The SQL below is from the Week 4 file and an actual MySQL run of `queries.py` with `echo=True`. 

### Q1 · Registered companies

**Week 4 SQL**

```sql
SELECT company_id, company_name, industry, headquarters_city
FROM companies;
```

**SQLAlchemy echo**

```sql
SELECT companies.company_id, companies.company_name, companies.industry, companies.headquarters_city
FROM companies
```

### Q2 · Assets in Mumbai

**Week 4 SQL**

```sql
SELECT asset_id, asset_name, asset_type, city, asset_value
FROM assets
WHERE city = 'Mumbai';
```

**SQLAlchemy echo**

```sql
SELECT assets.asset_id, assets.asset_name, assets.asset_type, assets.city, assets.asset_value
FROM assets
WHERE assets.city = %(city_1)s
-- Parameters: {'city_1': 'Mumbai'}
```

### Q3 · Assets by value

**Week 4 SQL**

```sql
SELECT asset_name, city, asset_value
FROM assets
ORDER BY asset_value DESC;
```

**SQLAlchemy echo**

```sql
SELECT assets.asset_name, assets.city, assets.asset_value
FROM assets ORDER BY assets.asset_value DESC
```

### Q4 · Five latest contract start dates

**Week 4 SQL**

```sql
SELECT contract_code, start_date, end_date, premium, status
FROM contracts
ORDER BY start_date DESC
LIMIT 5;
```

**SQLAlchemy echo**

```sql
SELECT contracts.contract_code, contracts.start_date, contracts.end_date, contracts.premium, contracts.status
FROM contracts ORDER BY contracts.start_date DESC
 LIMIT %(param_1)s
-- Parameters: {'param_1': 5}
```

### Q5 · Companies and their portfolios

**Week 4 SQL**

```sql
SELECT c.company_name, p.portfolio_name, p.risk_strategy
FROM companies AS c
INNER JOIN portfolios AS p ON p.company_id = c.company_id
ORDER BY c.company_name, p.portfolio_name;
```

**SQLAlchemy echo**

```sql
SELECT companies.company_name, portfolios.portfolio_name, portfolios.risk_strategy
FROM companies INNER JOIN portfolios ON portfolios.company_id = companies.company_id ORDER BY companies.company_name, portfolios.portfolio_name
```

### Q7 · Portfolios with no assets

**Week 4 SQL**

```sql
SELECT p.portfolio_id, p.portfolio_name, c.company_name
FROM portfolios AS p
INNER JOIN companies AS c ON c.company_id = p.company_id
LEFT JOIN assets AS a ON a.portfolio_id = p.portfolio_id
WHERE a.asset_id IS NULL;
```

**SQLAlchemy echo**

```sql
SELECT portfolios.portfolio_id, portfolios.portfolio_name, companies.company_name
FROM portfolios INNER JOIN companies ON companies.company_id = portfolios.company_id LEFT OUTER JOIN assets ON assets.portfolio_id = portfolios.portfolio_id
WHERE assets.asset_id IS NULL
```

### Q8 · Payout totals for all contracts

**Week 4 SQL**

```sql
SELECT ct.contract_code, COUNT(py.payout_id) AS payout_count,
       COALESCE(SUM(py.amount), 0.00) AS total_payout
FROM contracts AS ct
LEFT JOIN payouts AS py ON py.contract_id = ct.contract_id
GROUP BY ct.contract_id, ct.contract_code
ORDER BY ct.contract_code;
```

**SQLAlchemy echo**

```sql
SELECT contracts.contract_code, count(payouts.payout_id) AS payout_count, coalesce(sum(payouts.amount), %(coalesce_1)s) AS total_payout
FROM contracts LEFT OUTER JOIN payouts ON payouts.contract_id = contracts.contract_id GROUP BY contracts.contract_id, contracts.contract_code ORDER BY contracts.contract_code
-- Parameters: {'coalesce_1': Decimal('0.00')}
```

### Q10 · Portfolios worth over 20 million

**Week 4 SQL**

```sql
SELECT p.portfolio_name, SUM(a.asset_value) AS portfolio_asset_value
FROM portfolios AS p
INNER JOIN assets AS a ON a.portfolio_id = p.portfolio_id
GROUP BY p.portfolio_id, p.portfolio_name
HAVING SUM(a.asset_value) > 20000000.00
ORDER BY portfolio_asset_value DESC;
```

**SQLAlchemy echo**

```sql
SELECT portfolios.portfolio_name, sum(assets.asset_value) AS portfolio_asset_value
FROM portfolios INNER JOIN assets ON assets.portfolio_id = portfolios.portfolio_id GROUP BY portfolios.portfolio_id, portfolios.portfolio_name
HAVING sum(assets.asset_value) > %(param_1)s ORDER BY portfolio_asset_value DESC
-- Parameters: {'param_1': Decimal('20000000.00')}
```

### Q13 · Assets worth more than the average

**Week 4 SQL**

```sql
SELECT asset_name, city, asset_value
FROM assets
WHERE asset_value > (SELECT AVG(asset_value) FROM assets)
ORDER BY asset_value DESC;
```

**SQLAlchemy echo**

```sql
SELECT assets.asset_name, assets.city, assets.asset_value
FROM assets
WHERE assets.asset_value > (SELECT avg(assets.asset_value) AS avg_1
FROM assets) ORDER BY assets.asset_value DESC
```

### Q18 · Contracts with no payout rows

**Week 4 SQL**

```sql
SELECT ct.contract_code, ct.premium
FROM contracts AS ct
LEFT JOIN payouts AS py ON py.contract_id = ct.contract_id
WHERE py.payout_id IS NULL;
```

**SQLAlchemy echo**

```sql
SELECT contracts.contract_code, contracts.premium
FROM contracts LEFT OUTER JOIN payouts ON payouts.contract_id = contracts.contract_id
WHERE payouts.payout_id IS NULL
```
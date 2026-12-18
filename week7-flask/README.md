# Week 7 


`app/models.py` is an unchanged copy of `../week6-orm/models.py`. It includes Company, Portfolio, Asset, Contract and Payout so the existing relationships and constraints remain available. Only Asset has API endpoints.


## Setup

Use Python 3.11 or newer and MySQL 8. Run these commands from the repository root.

```bash
cd week7-flask
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export DATABASE_URL='mysql+pymysql://USER:PASSWORD@127.0.0.1:3306/climb_risk_week6'
```

Replace `USER`, `PASSWORD` and the database name with your values. URL-encode special characters in the password. Keep real credentials out of Git.


Use a database with the Week 6 tables and at least one portfolio. The examples below use portfolio ID `1`.

## Run locally

```bash
flask --app 'app:create_app("development")' run
```

The API is available at `http://127.0.0.1:5000`.

`create_app(config_name)` creates a new app for the chosen environment. There is no global Flask app. `DevelopmentConfig`, `TestingConfig` and `ProductionConfig` live in `app/config.py`. The factory reads `DATABASE_URL` from environment variables each time it runs.

## Endpoints

| Method | URL | Success |
| --- | --- | --- |
| GET | `/api/assets` | 200 |
| GET | `/api/assets/<id>` | 200 |
| POST | `/api/assets` | 201 |
| PUT | `/api/assets/<id>` | 200 |
| DELETE | `/api/assets/<id>` | 204 |

### Create

```bash
curl -i -X POST http://127.0.0.1:5000/api/assets \
  -H 'Content-Type: application/json' \
  -d '{"portfolio_id":1,"asset_name":"Office Tower","asset_type":"Property","city":"Trivandrum","asset_value":"1250000.50","acquired_on":"2026-01-15"}'
```

Example response body with status 201

```json
{
  "asset_id": 1,
  "portfolio_id": 1,
  "asset_name": "Office Tower",
  "asset_type": "Property",
  "city": "Trivandrum",
  "asset_value": "1250000.50",
  "acquired_on": "2026-01-15",
  "created_at": "2026-12-17T10:30:00"
}
```


### Read

```bash
curl -i http://127.0.0.1:5000/api/assets
curl -i http://127.0.0.1:5000/api/assets/1
```


### Update

```bash
curl -i -X PUT http://127.0.0.1:5000/api/assets/1 \
  -H 'Content-Type: application/json' \
  -d '{"city":"Pune","asset_value":"1300000.00"}'
```



### Delete

```bash
curl -i -X DELETE http://127.0.0.1:5000/api/assets/1
```



## Tests

Run from `week7-flask/`.

```bash
python -m pytest
```

The tests use Flask's test client and an in-memory SQLite database with foreign keys enabled. Test fixtures create the Week 6 tables and seed a company and one portfolio.

The four tests cover the assessment requirements.

- Create succeeds with 201.
- Invalid input returns 422 with field messages.
- Getting a missing asset returns 404.
- Delete succeeds with 204 and an empty response body.

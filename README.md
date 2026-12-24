# Watch Store

A demo e-commerce web app for browsing and ordering watches. It is built with Flask and SQLite, containerized with Docker, and deployed through a Jenkins pipeline.

> Payments are simulated. No real money is charged, so don't enter real card or banking details.

## Features

- 12 watches across Men, Women, Children and Senior Citizen categories
- Search by name, brand or specification
- Sorting by price or rating
- Session-based cart with quantity controls
- Coupon codes at checkout
- Demo checkout with UPI, Card, Net Banking and Cash on Delivery
- Order history stored in SQLite, also available as JSON

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12, Flask 3.0.3 |
| Frontend | HTML, CSS, Jinja2 templates |
| Database | SQLite |
| Server | Gunicorn (2 workers) |
| DevOps | Docker, Docker Compose, Jenkins |

## Project structure

```
.
├── app.py               # Routes, product data, cart and order logic
├── templates/           # Jinja2 HTML templates
├── requirements.txt     # Python dependencies
├── Dockerfile           # Container image
├── docker-compose.yml   # Service, port and data volume
└── Jenkinsfile          # CI/CD pipeline
```

## Getting started

### Run with Docker Compose

Requires Docker with the Compose plugin.

```bash
git clone https://github.com/KeerthivelRK/Watch-Store-Project.git
cd Watch-Store-Project
docker compose up -d --build
```

Open http://localhost:5000. To stop the app, run `docker compose down`. Orders are kept in the `watch_v2_data` volume.

### Run locally

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
export DB_PATH=./data/orders.db # PowerShell: $env:DB_PATH="./data/orders.db"
python app.py
```

Set `DB_PATH` as shown, because the default (`/data/orders.db`) is meant for the container.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `DB_PATH` | `/data/orders.db` | SQLite database location |
| `SECRET_KEY` | demo value in `app.py` | Signs the session cookie. Override it outside local testing. |

## Coupon codes

| Code | Discount |
|---|---|
| `SAVE10` | 10% off |
| `WATCH20` | 20% off |
| `FLAT500` | ₹500 off |

## Routes

| Method | Route | Description |
|---|---|---|
| GET | `/` | All watches, with `q` and `sort` parameters |
| GET | `/category/<cat>` | `men`, `women`, `children` or `senior` |
| GET | `/cart` | View cart |
| POST | `/api/cart` | Add an item (`watch_id`, `qty`) |
| POST | `/cart/update` | Increase, decrease or remove an item |
| GET, POST | `/payment` | Checkout |
| GET | `/orders` | Order history page |
| GET | `/api/orders` | Order history as JSON |

`sort` accepts `featured`, `price_asc`, `price_desc` or `rating`.

## CI/CD pipeline

The `Jenkinsfile` has three stages:

1. **Checkout** pulls the source code.
2. **Deploy with Docker Compose** builds and starts the container.
3. **Smoke Check** requests `/category/children` and fails the build if it returns an HTTP error.

The Jenkins agent needs Docker, the Compose plugin and `curl`, plus permission to run Docker commands.

## Limitations

- There is no authentication: `/orders` and `/api/orders` show every customer's name and address. Don't expose this app publicly with real data.
- The product catalogue is hard-coded in `app.py`.
- There is no real payment gateway or automated test suite.

## Author

[KeerthivelRK](https://github.com/KeerthivelRK)

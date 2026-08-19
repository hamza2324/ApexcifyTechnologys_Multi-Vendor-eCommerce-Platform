# Multi-Vendor eCommerce Platform

Django 4.2 project (Apexcify Technologies internship-style naming) with apps for **products, cart, orders, reviews, dashboard**, Django REST Framework, and SimpleJWT. Database drivers for PostgreSQL and MySQL are listed; a `db.sqlite3` file is committed.

## Technology stack

- Python, Django 4.2, DRF, SimpleJWT
- python-decouple
- Templates + static/media

## Installation

```bash
git clone https://github.com/hamza2324/ApexcifyTechnologys_Multi-Vendor-eCommerce-Platform.git
cd ApexcifyTechnologys_Multi-Vendor-eCommerce-Platform
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Use `.env.example` as the template. **A `.env` file is committed in this repository** — rotate any secrets it contains, remove `.env` from git, and keep `db.sqlite3` out of version control going forward.

`.runserver.err` / `.runserver.out` are local logs and should be gitignored.

## Limitations

- Internship/prototype codebase; review auth and payment assumptions before any real deployment.

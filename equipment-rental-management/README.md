# Equipment Rental Management (ERM)

A small Flask REST API for tracking equipment, renters, and rentals. Data is
stored **in memory** (plain Python objects, no database) and is reset every
time the app restarts — this project is meant to run before you've covered
databases.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

The API runs at `http://127.0.0.1:5000`.

## Web UI

Open `http://127.0.0.1:5000/` in a browser for a basic HTML front end (plain
forms and tables, no JavaScript) to add/delete equipment and renters, and
check equipment in/out:

| Page | Path |
|---|---|
| Home | `/` |
| Equipment | `/ui/equipment` |
| Renters | `/ui/renters` |
| Rentals | `/ui/rentals` |

This UI is separate from the JSON API below — it's there so you can see the
app working without a REST client, and calls the same in-memory store.

## Entities

- **Equipment**: `id, name, category, total_units, available_units`
- **Renter**: `id, name, email, membership_date`
- **Rental**: `id, equipment_id, renter_id, rental_date, due_date, return_date`

## JSON API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/equipment` | List all equipment |
| POST | `/equipment` | Add an equipment item |
| GET | `/equipment/<id>` | Get one equipment item |
| PUT | `/equipment/<id>` | Update an equipment item |
| DELETE | `/equipment/<id>` | Delete an equipment item |
| GET | `/renters` | List all renters |
| POST | `/renters` | Create a renter |
| GET | `/renters/<id>` | Get one renter |
| PUT | `/renters/<id>` | Update a renter |
| DELETE | `/renters/<id>` | Delete a renter |
| POST | `/rentals` | Check out equipment (`equipment_id`, `renter_id`) |
| PUT | `/rentals/<id>/return` | Return rented equipment |
| GET | `/rentals?renter_id=&equipment_id=` | Look up rentals |
| GET | `/reports/rented` | Report of currently rented (unreturned) equipment |
| GET | `/reports/overdue` | Report of unreturned rentals past their due date, with `days_overdue` |
| POST| /rentals/<rental_id>/reminder | Send an overdue-return reminder to the renter. 404 if the rental is not found; 400 if already returned or not overdue; otherwise 200 with `reminder_sent` true/false. |

## Tests

Unit and API tests (these run in CI):

```bash
python -m pytest --ignore=tests/e2e
```

## Running with Docker

**Prerequisites:** Docker Desktop (Windows/macOS) or Docker Engine (Linux).
Check the install with `docker --version`.

Run these from the `equipment-rental-management/` folder:

```bash
# Build the image
docker build -t cisc327-a4 .

# Run the container (the app listens on port 5000)
docker run --rm -p 5000:5000 --name erm cisc327-a4
```

Open `http://localhost:5000/` in a browser. To stop the container, press
`Ctrl+C` in its terminal or run `docker stop erm` from another terminal.
`--rm` removes the container once it stops.

The image is also on Docker Hub:

```bash
docker pull <dockerhub-user>/cisc327-a4:latest
docker run --rm -p 5000:5000 <dockerhub-user>/cisc327-a4:latest
```

**Exposed port:** 5000 (the container serves on `0.0.0.0:5000`).

**Data does not persist:** the app keeps all data in memory, so everything
you add is lost when the container stops. Each `docker run` starts empty.

> macOS: if port 5000 is already in use, turn off AirPlay Receiver
> (System Settings → General → AirDrop & Handoff).

## End-to-end (E2E) tests

The browser tests in `tests/e2e/` use Playwright to click through the web
UI. They need a running copy of the app, either local or in Docker.

```bash
# One-time setup
pip install -r requirements.txt -r requirements-e2e.txt
python -m playwright install chromium

# Terminal 1: start the app, either locally...
python run.py
# ...or in Docker
docker run --rm -p 5000:5000 cisc327-a4

# Terminal 2: run the tests (--headed shows the browser)
python -m pytest tests/e2e -v --headed
```

The tests target `http://localhost:5000` by default. Set `BASE_URL` to test a
different address, e.g. `BASE_URL=http://localhost:5001 python -m pytest tests/e2e -v`.
Each test creates its own equipment and renters with unique names, so the
tests can run in any order and against a server that already has data.


# Sajha Yatra

Hackathon UDAAN · ST04

If you're travelling from one town to another in Nepal and have an hour to spare, where could you stop along the way?

We want to help travellers find nearby communities, see what people make or grow there, and plan stops around their interests and time. We'd also like local sellers to be able to put orders together so a traveller can pick everything up at one stop.

## Where we're starting

Browse communities and search for meals, stays, guides, cultural activities, farm visits, workshops and local products in English or नेपाली. An artisan can offer a workshop and sell a basket without hosting overnight guests.

Providers can manage their own listings or authorize a local coordinator to help. A second person checks each submission before it goes public.

Try the route demo to see how much driving a stop adds. Compare up to three communities on a map or in a list. The examples use fictional meeting points and controlled times. We still need verified locations and road estimates for a live route. Personalized itineraries and orders are planned.

## Stack

```mermaid
flowchart LR
    A[React + Tailwind CSS] <--> B[Flask] <--> C[(SQLite)]
```

## Run it locally

Use Node 24 with npm and Python 3.12 with pip and venv. Start at the repository root. The defaults work without a configuration file. For local changes, copy [.env.example](.env.example) to `.env`. Keep secrets out of `VITE_*` values and local datasets in `data/`.

**Windows PowerShell** — set up the backend and start Flask.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
.\.venv\Scripts\python.exe -m flask --app backend.app db-upgrade
.\.venv\Scripts\python.exe -m flask --app backend.app run
```

**Linux** — use these commands instead.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r backend/requirements.txt
.venv/bin/python -m flask --app backend.app db-upgrade
.venv/bin/python -m flask --app backend.app run
```

**Client** — open another terminal at the root on either system. If PowerShell blocks npm scripts, use `npm.cmd` and `npx.cmd`.

```sh
cd frontend
npm ci
npm run dev
```

Visit [the app](http://127.0.0.1:5173/) and [API health](http://127.0.0.1:5000/api/health). Stop each server with **Ctrl+C** in its terminal. To restart, repeat just the Flask and Vite run commands. After pulling schema changes, stop Flask and repeat `db-upgrade` first.

To check recovery, stop Flask while the page is open. Wait for the connection error, start Flask again and select **Try again**. The page should reconnect without losing your language choice.

## Local accounts

Create a traveller account with an email or phone and a password of at least eight characters. Save your recovery codes privately. The local pilot sends no email or SMS and leaves contact details unverified.

## Try the marketplace and route demo

Development starts empty. For a separate demo, stop Flask and open a new PowerShell terminal at the root. Keep Vite running. Use the first two lines whenever starting a demo session. Run the administrator and seed commands once on a fresh demo database.

```powershell
$env:APP_ENV = "demo"
$env:SQLITE_DATABASE_PATH = "instance/demo.sqlite3"
.\.venv\Scripts\python.exe -m flask --app backend.app db-upgrade
.\.venv\Scripts\python.exe -m flask --app backend.app create-admin
.\.venv\Scripts\python.exe -m flask --app backend.app seed-demo
.\.venv\Scripts\python.exe -m flask --app backend.app run
```

On Linux, use `export APP_ENV=demo SQLITE_DATABASE_PATH=instance/demo.sqlite3` and `.venv/bin/python`. A fresh demo creates three fictional communities, six offerings and unique local sign-ins. Save all codes and passwords privately. Open [Explore](http://127.0.0.1:5173/explore) and search for **bamboo**. No login is needed to browse.

Open [Plan a route](http://127.0.0.1:5173/plan), choose **Choose manually** and keep the example departure at 7 am Nepal time on the day after seeding. Select **20** and **Find stops**, then add Reed Valley. The direct drive is 90 minutes and the new drive is 110 minutes. Remove the stop and try 19 minutes to see it drop out. The examples repeat weekly for 12 weeks. Use a matching day if returning later.

The Dhangadhi to Shuklaphanta example is for practice only. Development opens in browse mode. A previously seeded demo has no route fixtures, so keep it intact and use a fresh path ending in `demo.sqlite3` for this example. The map uses Leaflet and a local diagram. No map service key is needed.

To return to development, stop Flask with **Ctrl+C**, close the demo terminal and start Flask from a fresh terminal. Keep real partner records out of the demo.

The Flask commands `db-status`, `db-backup` and `cleanup-expired` check the migration version, take a local snapshot and remove expired records respectively. Run cleanup daily while the demo is active. Backups in `backend/instance/backups/` contain private data. Keep them outside Git.

**Team** — Pradeep Pant, Riya Joshi, and Bikash Tharu

[MIT License](LICENSE)

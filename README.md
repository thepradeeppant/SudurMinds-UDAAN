# Sajha Yatra

Hackathon UDAAN · ST04

If you're travelling from one town to another in Nepal and have an hour to spare, where could you stop along the way?

We want to help travellers find nearby communities, see what people make or grow there, and plan stops around their interests and time. We'd also like local sellers to be able to put orders together so a traveller can pick everything up at one stop.

## Where we're starting

The first screen works in English and नेपाली. It checks whether Flask can reach SQLite and lets you retry if the connection drops. We're planning one route in Kanchanpur. Community listings, trip planning and orders are still ahead of us.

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
.\.venv\Scripts\python.exe -m flask --app backend.app run
```

**Linux** — use these commands instead.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r backend/requirements.txt
.venv/bin/python -m flask --app backend.app run
```

**Client** — open another terminal at the root on either system. If PowerShell blocks npm scripts, use `npm.cmd` and `npx.cmd`.

```sh
cd frontend
npm ci
npm run dev
```

Visit [the app](http://127.0.0.1:5173/) and [API health](http://127.0.0.1:5000/api/health). The first health request opens the local database. Stop each server with **Ctrl+C** in its terminal. To restart, repeat just the Flask and Vite run commands.

To check recovery, stop Flask while the page is open. Wait for the connection error, start Flask again and select **Try again**. The page should reconnect without losing your language choice.

**Team** — Pradeep Pant, Riya Joshi, and Bikash Tharu

[MIT License](LICENSE)

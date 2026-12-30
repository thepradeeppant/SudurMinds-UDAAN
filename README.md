# Sajha Yatra

Hackathon UDAAN · ST04

If you're travelling from one town to another in Nepal and have an hour to spare, where could you stop along the way?

We want to help travellers find nearby communities, see what people make or grow there, and plan stops around their interests and time. We'd also like local sellers to be able to put orders together so a traveller can pick everything up at one stop.

## Try a route in Sudurpashchim

Open [Plan a route](http://127.0.0.1:5173/plan) and type a place or district in **From** and **To** in English or नेपाली. Choose a suggestion with a tap or the arrow keys and Enter. Or preview **Dhangadhi → Ghodaghodi Lake** under **Suggested drives**. Numbered pins on the local street map match the community cards. Stops are approximate and prices are examples. The directory covers 122 mapped places across all nine districts, including 45 featured places and 18 suggested drives.

Development shows a road preview without partner records. The optional demo adds fictional hosts and lets you **Build a sample day**. Distances and driving times come from a local road model. Routes end at nearby road points, sometimes hundreds of metres from a landmark. Traffic, closures, turn restrictions, terrain and access to entrances need local checks. Please don't use the preview for navigation.

In demo mode, choose **Add stop** for Chaumala and Masuriya, then **Create itinerary**. Check the order, set a group or per-person budget and enter extra costs for the whole trip. Use **Fill blanks with demo costs** for a quick example. A blank charge stays unknown. Compare the stops, open a plan and remove an activity to see the day and trip totals change.

## What you can try

Browse communities and search for meals, stays, guides, cultural activities, farm visits, workshops and local products in English or नेपाली. An artisan can offer a workshop and sell a basket without hosting overnight guests.

Providers can manage their own listings or authorize a local coordinator to help. A second person checks each submission before it goes public.

Choose up to three communities along a route and plan a trip of one to three days. Compare the cost, the experiences and how much of your spending could go to local providers. Save a plan and send each community its part of your request.

For a group, ask one community for a mix of services and products. You can check a quote, ask for changes or cancel from **My requests**. Once you agree, the coordinator can split work across willing providers and place temporary holds.

Providers can accept or decline each assignment. A coordinator can record an authorized reply from someone who works offline. When everyone agrees, the traveller reviews the final price, times and community rules before confirming. The app tracks services, pickup and feedback.

After delivery, the team can record a payment and check how much each provider received. Reports keep projected spending, verified payments and refunds separate. The demo uses fictional records. No money moves through the app.

## Stack

```mermaid
flowchart LR
    A[React + Tailwind CSS] <--> B[Flask] <--> C[(SQLite)]
```

## Run the tests

After the local setup below, activate the root virtual environment with `.\.venv\Scripts\Activate.ps1` on Windows or `source .venv/bin/activate` on Linux. Run from the repository root. Keep the browser test ports 5011 and 5174 free.

```sh
python -m pip install -r backend/requirements-dev.txt
python -m pytest -q backend/tests
cd frontend
npx playwright install chromium
npm run lint
npm test
npm run build
npm run test:e2e
```

The suites use disposable fixtures. No partner data, demo sign-in or live payment service is needed.

| Journey | Where to check |
| --- | --- |
| Route search, community selection and maps | [Regional browser test](frontend/tests/regional.spec.js) |
| Pricing, itinerary edits and saved plans | [Planner tests](backend/tests/test_planner.py) · [Itinerary browser test](frontend/tests/itinerary.spec.js) |
| Individual booking and 20-bag reassignment through settlement | [End-to-end API tests](backend/tests/test_release.py) |
| Privacy and financial reporting | [Report access](backend/tests/test_report_privacy.py) · [Reconciliation](backend/tests/test_reconciliation.py) |

The [pilot brief](docs/pilot-brief.md) describes the roles, data flows and limits of the demonstration.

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

Create a traveller account with an email or phone and a password of at least eight characters. After signup, open **Account → Security → Get recovery codes** and save the codes privately. The local pilot sends no email or SMS and leaves contact details unverified.

## Try the local demo

Development starts empty. For a separate demo, stop Flask and open a new PowerShell terminal at the root. Keep Vite running. Use the first two lines whenever starting a demo session. Run the administrator and seed commands once on a fresh demo database.

```powershell
$env:APP_ENV = "demo"
$env:SQLITE_DATABASE_PATH = "instance/demo.sqlite3"
.\.venv\Scripts\python.exe -m flask --app backend.app db-upgrade
.\.venv\Scripts\python.exe -m flask --app backend.app create-admin
.\.venv\Scripts\python.exe -m flask --app backend.app seed-demo
.\.venv\Scripts\python.exe -m flask --app backend.app seed-itinerary-demo
.\.venv\Scripts\python.exe -m flask --app backend.app seed-booking-demo
.\.venv\Scripts\python.exe -m flask --app backend.app seed-allocation-demo
.\.venv\Scripts\python.exe -m flask --app backend.app seed-workflow-demo
.\.venv\Scripts\python.exe -m flask --app backend.app seed-earnings-demo
.\.venv\Scripts\python.exe -m flask --app backend.app seed-region-demo
.\.venv\Scripts\python.exe -m flask --app backend.app run
```

On Linux, use `export APP_ENV=demo SQLITE_DATABASE_PATH=instance/demo.sqlite3` and `.venv/bin/python`. The first seed creates three fictional communities, six offerings and unique local sign-ins. The optional second seed adds eleven examples for the itinerary planner. Run each seed only once. Save all codes and passwords privately. Open [Explore](http://127.0.0.1:5173/explore) and search for **bamboo**. No login is needed to browse.

The last seed adds 40 fictional host groups, 160 providers and 320 offers across nine districts. It needs the preceding seeds. The full demo has 43 communities and 344 offerings, including the three controlled examples. Check the sample day's transport, entry fees and taxes before using the planner.

In **Communities**, try searching for **ढिक्री**, **allo** or **paper**. Select a district and open a card to see two short readings under **Around the district**. The [regional guide](backend/app/demo_guides.py) links to public sources. The [host names and menus](backend/app/demo_stops.py), service times, prices and shared meeting points are fictional. No listing implies a real partnership, booking or park permit.

Try **Dhangadhi → Ghodaghodi Lake** and look for the bamboo workshop in Chaumala or lunch in Masuriya. Expand **More experiences** to see all activities, prices and pickup times. The [Communities page](http://127.0.0.1:5173/communities) has the full demo directory. Photos illustrate a region or activity. They don't identify participating providers or their premises.

For a repeatable detour test open [Plan a route](http://127.0.0.1:5173/plan), select **Controlled example**, choose **Choose manually** and keep the example departure at 7 am Nepal time on the day after seeding. Select **20** and **Find stops**, then add Reed Valley. The direct drive is 90 minutes and the new drive is 110 minutes. Remove the stop and try 19 minutes to see it drop out. The examples repeat weekly for 12 weeks. Use a matching day if returning later.

Open [Itinerary](http://127.0.0.1:5173/itinerary) and select **Open sample itinerary**. The two-day trip costs NPR 4,250, including NPR 3,250 in projected community spending. Remove the artisan workshop to see both figures drop by NPR 400. Sign in to save the plan privately. A saved plan reserves nothing.

To plan your own trip, select a stop and choose **Create itinerary**. Enter your total or per-person budget. Leave unknown costs blank and use zero only for charges already included or inapplicable. Try **Budget Friendly**, **Best Experience** and **Community Impact**. Plans that win multiple modes appear once.

The fictional itinerary uses controlled times. If an old demo lacks route data, preserve it and use a fresh path ending in `demo.sqlite3`.

### Try a request

1. Sign in as the demo traveller for community A. Save the sample itinerary and open **Booking review**. The outside wildlife visit stays separate, leaving NPR 3,250 for Reed Valley.
2. Open **Group request** and choose **Use fictional group of 20**. Lunches cost NPR 7,000, bags cost NPR 10,000 and the guide charges NPR 2,000 for the group. Review the pickup window and send the request.
3. In a separate browser profile, sign in as the demo coordinator for A. Open **Coordinator inbox**, find the same reference, start review and send a quote.
4. Return to **My requests** and reopen the request to compare terms. Changes need your approval. Updates and messages stay in the app.

### Share the work

After the traveller accepts the quote, reopen the request as coordinator. Choose **Collective allocation**, check each item against its specification and select **Match**. **Generate proposal** shows two kitchens, three artisans and one guide sharing NPR 19,000. Each provider can opt in or pause.

To try a shortage, open **Coordination**, pause Artisan C and recalculate. Five bags are missing. Hold the available portion, resume Artisan D and recalculate again. The other shares stay in place. **Approve and hold** protects capacity for up to 24 hours, subject to the service cutoff. The amounts are estimates until work is agreed and completed.

### Confirm and collect

1. In **Community operations**, open the request. Record a fictional assisted reply with a short reference. For self-service work, use the assigned provider’s **My work** screen. Try declining one share and filling the gap before verification.
2. Choose **Verify coverage**. In **My trips**, the traveller reviews the services, total and cultural rules, then confirms. Each community confirms separately.
3. During the service window, report delivery and have the traveller confirm receipt. For products, mark the goods ready. At pickup the traveller gets a short-lived code and the coordinator verifies it with the quantities collected.
4. Leave feedback for a completed item. It stays private unless the traveller opts in and an independent reviewer approves publication.

Keep the page open when offline. Check the latest status before retrying an unanswered action. The app never confirms work offline.

The Flask command `process-workflows` checks deadlines and reminders between visits. Run it periodically if nobody is using the app. For a local messaging rehearsal, set `$env:EXTERNAL_DELIVERY_MODE = "simulated"` in the demo terminal before starting Flask. Use `process-notifications` in a second terminal with the same demo settings. This only updates the local queue.

### Check where the money went

1. In the fresh demo, sign in as community A’s coordinator and open **Earnings & impact**. Look for `DEMO-20` in the individual records. Two cooks, three artisans and one guide share NPR 19,000. The dashboard also includes other examples.
2. As provider A, open **My earnings** and record the NPR 400 workshop payment with a fictional reference. In another browser profile, sign in as traveller A and verify it under **Payments & contribution**. Refresh the coordinator report. Revenue should increase by NPR 400 once.
3. Open **Impact** to see how two artisans from one household are counted. **Import review** shows a duplicate and the corrected fictional preview. Keep real names, contacts and payment details out of this demo.

For the optional simulated payment method, set `$env:PAYMENT_SIMULATION_ENABLED = "true"` in the demo terminal before running Flask. Real imports and payment gateways are disabled. Public impact summaries are off by default.

### Run a seeded demo alongside development

After the one-time setup above, you can keep development on port 5173 and run the demo in two separate terminals from the project root. Use **Ctrl+C** in each to stop it. The demo account passwords are generated when seeding. No sign-in is needed to explore stops.

```powershell
$env:APP_ENV = "demo"
$env:SQLITE_DATABASE_PATH = "instance/demo.sqlite3"
$env:SAJHA_PORT = "5050"
.\.venv\Scripts\python.exe -m backend.serve
```

```powershell
$env:FLASK_RUN_PORT = "5050"
Set-Location frontend
npm run dev -- --mode showcase --host localhost --port 5180 --strictPort
```

Open [demo routes](http://localhost:5180/plan), [community stops](http://localhost:5180/communities) or [the marketplace](http://localhost:5180/explore). The sample services run for 12 weeks from the day after seeding. For later presentations, create a fresh demo in a separate directory.

### A road check in Sudurpashchim

We compared driving from [Dhangadhi Bus Park](https://mapcarta.com/N1459879748) to the road near the [mapped reserve office](https://mapcarta.com/N4445359089), with and without [Mahendranagar Park](https://mapcarta.com/W249854445). The stop added about three minutes of driving in the saved estimate. The road point is 147 metres from the office marker. The entrance, community access and current road conditions still need local verification.

The preview uses a saved [OSRM / FOSSGIS](https://routing.openstreetmap.de/about.html) comparison with map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under the ODbL. [Report a map correction](https://www.openstreetmap.org/fixthemap). No service key is needed.

To return to development, stop Flask with **Ctrl+C**, close the demo terminal and start Flask from a fresh terminal. Keep real partner records out of the demo.

The Flask commands `db-status`, `db-backup` and `cleanup-expired` check the migration version, take a local snapshot and remove expired records respectively. Run cleanup daily while the demo is active. Backups in `backend/instance/backups/` contain private data. Keep them outside Git.

**Team** — Pradeep Pant, Riya Joshi, and Bikash Tharu

## Sources and licence

The separate demo uses [local catalogue illustrations and Wikimedia Commons photographs](backend/demo_media/). Open the information icon on a Commons photo for the photographer, source and licence. The [credit list](backend/app/demo_photos.py) records the filenames and terms. Images illustrate activities and products and may show another location.

The [MIT licence](LICENSE) covers project code. The [regional data](data/processed/sudurpashchim/) is derived from the [Geofabrik Nepal extract](https://download.geofabrik.de/asia/nepal.html) © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [source record](data/processed/sudurpashchim/attribution.json) describes our static speed assumptions, informed by the [OSRM car profile](https://github.com/Project-OSRM/osrm-backend/blob/master/profiles/car.lua). Regional background comes from the [Nepal Tourism Board](https://ntb.gov.np/en/sudurpaschim-province).

Photos via Wikimedia Commons, resized for the web under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) — [Ghodaghodi Lake by Gagan Raj Rai](https://commons.wikimedia.org/wiki/File:Ghoda_ghodi_lake,_Kailali.JPG) and [Dodhara Chandani bridge by Shivagoutam](https://commons.wikimedia.org/wiki/File:Chadani_Dodhara_Suspension_Bridge.JPG).

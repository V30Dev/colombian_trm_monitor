# Colombian TRM Monitor
A Python CLI that fetches Colombia's official USD/COP exchange rate (TRM), converts USD amounts to COP, and alerts when the rate crosses a configurable threshold.

## Scenario / Problem

**Scenario:** a Colombian SME that imports supplies and pays its vendors in US dollars.

Every morning, someone on the team searches Google for the day's TRM (Colombia's official USD/COP exchange rate), copies it into Excel, and manually calculates how much each USD invoice costs in pesos. This process wastes time, invites copy-paste errors, and nobody gets notified when the dollar rises — so payments are often made at a worse rate than necessary.

## Solution

| Pain point | How the tool solves it |
|---|---|
| Manual daily lookup | One command fetches the TRM in force today from Colombia's open data API |
| Copy-paste and calculator errors | `--usd` converts any USD amount to COP using the official rate |
| Nobody notices when the dollar rises | Configurable threshold triggers an alert in the console |
| Hard-to-read numbers | Output uses Colombian formatting (`$3.490,52`, `dd/mm/yyyy`) |
| Fragile scripts | Network, HTTP, and data errors show clear messages instead of tracebacks |

## Result

A manual three-step routine (search, copy, calculate) becomes a single command that runs in seconds — with no copy-paste errors and an automatic alert when the rate crosses the company's threshold.

## Requirements

- Python 3.10+
- `requests`
- `python-dotenv`

## Installation

```powershell
git clone https://github.com/V30Dev/colombian_trm_monitor.git
cd colombian_trm_monitor
python -m venv .venv
.venv\Scripts\activate               # macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Configuration

Create your `.env` file from the template:

```powershell
Copy-Item .env.example .env          # macOS/Linux: cp .env.example .env
```

Both variables are optional:

| Variable | Description |
|---|---|
| `TRM_ALERT_THRESHOLD` | Shows an alert when the TRM is above this value (e.g. `3400`) |
| `SOCRATA_APP_TOKEN` | App token for higher API rate limits. The tool works without it |

## Usage

Show today's TRM:

```
$ python trm_monitor.py
TRM: $3.490,52 COP · valid from 08/12/2026 to 09/12/2026
```

Convert a USD amount:

```
$ python trm_monitor.py --usd 1500
TRM: $3.490,52 COP · valid from 08/12/2026 to 09/12/2026
USD $1,500.00 = COP $5.235.780,00
```

Alert when the threshold is crossed (`TRM_ALERT_THRESHOLD=3400`):

```
$ python trm_monitor.py
⚠️  Alert: TRM is above $3.400,00⚠️
TRM: $3.490,52 COP · valid from 08/12/2026 to 09/12/2026
```

Without internet:

```
$ python trm_monitor.py
ERROR: Connection Error, please check you are online
```

## Data source

[TRM dataset](https://www.datos.gov.co/d/32sa-8pi3) from Colombia's open data portal (datos.gov.co), served through the Socrata Open Data API.

## What I learned

- **Look at the data before trusting assumptions.** I first queried the TRM by `vigenciadesde = today` and got nothing on a Monday. Inspecting the raw records showed that one TRM covers the whole weekend (Sat–Mon), and that the next day's rate is published in advance. So "latest record" ≠ "today's rate". I switched to a range query: `vigenciadesde <= today AND vigenciahasta >= today`.
- **Make errors honest.** A mistyped URL crashed with `KeyError: 0`, which had nothing to do with the real cause: the API returned a 404 with an error object instead of a list. Calling `raise_for_status()` before parsing turns misleading crashes into the actual HTTP error, so each failure family (network, HTTP, empty data) gets its own clear message.
- **Clean data at the boundary.** The API returns numbers and dates as strings. `get_trm` converts them once, right where they enter the program; `format_trm` only handles presentation; `main` is the only place that prints. That separation made each new feature (conversion, alerts) easy to add.
# Colombian TRM Monitor

## Scenario / Problem

**Scenario:** a Colombian SME that imports supplies and pays its vendors in US dollars.

Every morning, someone on the team searches Google for the day's TRM (Colombia's official USD/COP exchange rate), copies it into Excel, and manually calculates how much each USD invoice costs in pesos. This process wastes time, invites copy-paste errors, and nobody gets notified when the dollar rises — so payments are often made at a worse rate than necessary.

## Solution
> 🚧 Work in progress

## Result
> 🚧 Work in progress

## Requirements
- Python 3.10+
- requests

## Installation

```powershell
git clone https://github.com/V30Dev/colombian_trm_monitor.git
cd colombian_trm_monitor
python -m venv .venv
.venv\Scripts\activate               # macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Usage

```
$ python trm_monitor.py
TRM: $3.523,12 COP · valid from 05/12/2026 to 07/12/2026
```

```
$ python trm_monitor.py --usd 1500
TRM: $3.490,52 COP · valid from 08/12/2026 to 09/12/2026
USD $1,500.00 = COP $5.235.780,00
```

## What I learned
> 🚧 Work in progress
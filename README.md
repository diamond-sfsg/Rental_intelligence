# Rental Dashboard

Rental market intelligence dashboard extracted from `AI Deep Learning Project.ipynb`.

## Structure

- `src/rental_dashboard/`: importable Python package
- `config/.env.example`: API key and database path template
- `notebooks/`: notebook usage notes
- `.venv/`: local virtual environment

## Setup

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Copy `config/.env.example` to `config/.env` and fill in keys as needed:

```text
RENTCAST_API_KEY=
OPENAI_API_KEY=
FRED_API_KEY=
DB_PATH=market_monitor.db
```

## Run

From PowerShell:

```powershell
$env:PYTHONPATH = "src"
python -m rental_dashboard 92612 --no-display
```

Streamlit UI:

```powershell
.\.venv\Scripts\streamlit run streamlit_app.py
```

From a notebook:

```python
import sys
sys.path.append("../src")

from rental_dashboard import run_market_analysis

result = run_market_analysis("92612")
```

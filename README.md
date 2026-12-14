# VisionPulse frontend

The Streamlit dashboard uses the local [VisionPulse backend](https://github.com/kazimsalmani2-sudo/cctv-backend). Start that service first in a separate terminal.

## Run from this repository in PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address 127.0.0.1
```

Open http://127.0.0.1:8501. The API listens on 127.0.0.1:8765. Set VISIONPULSE_PORT in both terminals to change the port. This is a single-user setup. The API has no authentication and should stay on loopback.

## Tests

Install pytest and run `python -m pytest -q`.

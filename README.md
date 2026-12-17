# VisionPulse frontend

The Streamlit dashboard uses the local [VisionPulse backend](https://github.com/kazimsalmani2-sudo/cctv-backend). Start that service first in a separate terminal.

## Code layout

**frontend/** contains the API client and intro. Use **pages/** for dashboard screens, **features/** for shared workflows, **ui/** for navigation and components, and **assets/** for styles and graphics.

## Run from this repository in PowerShell

On first launch create a local operator with a password of at least 12 characters. The dashboard stores a salted password hash in the ignored file `data/operator.json`. This login protects the Streamlit UI only. Keep both services on loopback.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address 127.0.0.1
```

Open http://127.0.0.1:8501. The API listens on 127.0.0.1:8765. Set VISIONPULSE_PORT in both terminals to change the port. This is a single-user setup. The API has no authentication and should stay on loopback.

## Analyze footage

Upload a clip in CCTV Monitoring, enable **Include AI analysis**, and choose **Process Video**. Alternatively select **Run AI analysis** on People Detection, Object Monitoring or Activity Recognition. The three views share results. Use Room Analytics to plot occupancy for one video. Open CCTV Monitoring → Analysis history for earlier completed runs and exports. Use Alerts & Notifications to review possible events.

## Tests

Install pytest and run `python -m pytest -q`.

# TeleCyber Intelligence (desktop)
Telecom site supervision and security incident tracking. Python + SQLite, no extra packages.

- Windows: run `INSTALLER.bat` once, then double-click the TeleCyber icon.
- Other systems: `python server.py`
- Features: admin login, incident workflow, rule-based detection, CSV import/export, site map.
- All bundled data is simulated.

Created by Sabir MGALLES

## Roles
The first account is admin. Analysts handle incidents but cannot add sites or users.

## ML model (optional)
`pip install -r requirements-ml.txt`, then `python ml.py <CIC-IDS2017 CSV folder>`. Precision and recall are printed and saved to `metrics.json`. Then import a CIC-IDS2017 CSV in the app.

## Tests
`python -m unittest test_app`

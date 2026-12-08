# Minimal Delta Lake Application

This project demonstrates Delta Lake table versioning and Time Travel with Python,
Pandas, delta-rs (`deltalake`), and Streamlit. The graphical interface is isolated
in the `interface/` folder and does not change the existing Bronze/Silver/Gold scripts.

## Requirements

- Python 3.10 or newer
- The packages in `requirements.txt`

## Installation

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run

From the project root:

```powershell
streamlit run interface/app.py
```

Open the local URL printed by Streamlit.

## Test Versioning

1. Upload a CSV file and click **Write CSV to Delta Table**.
2. The first upload creates local table `data/delta_table` at version 0.
3. Upload a modified CSV and write it again to create version 1.
4. Repeat with other modifications to create version 2 and subsequent versions.
5. Check **Version History** to see actual records from the Delta transaction log.
6. Select version 0 or any other version under **Time Travel** to read that exact snapshot.

Every write uses `write_deltalake(..., mode="overwrite")`. Delta Lake creates the
transaction-log entries and version numbers; the application does not maintain a
custom version counter. Restarting the app still exposes the persisted table and history.

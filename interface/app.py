from io import BytesIO
from pathlib import Path
import sys

import pandas as pd
import streamlit as st


INTERFACE_DIR = Path(__file__).resolve().parent
if str(INTERFACE_DIR) not in sys.path:
    sys.path.insert(0, str(INTERFACE_DIR))

from delta_operations import (  # noqa: E402
    get_history,
    read_latest_table,
    read_table_version,
    write_csv_table,
)


st.set_page_config(page_title="Delta Lake CSV Demo", layout="wide")
st.title("Minimal Delta Lake CSV Demo")

st.header("1. Upload CSV")
uploaded_file = st.file_uploader("Choose a CSV file", type=["csv"])

if st.button("Write CSV to Delta Table", type="primary", disabled=uploaded_file is None):
    try:
        df = pd.read_csv(BytesIO(uploaded_file.getvalue()))
        new_version = write_csv_table(df)
        st.success(
            f"CSV written successfully as Delta Lake version {new_version}. "
            "The table and transaction history are stored locally."
        )
        st.dataframe(df, use_container_width=True)
    except pd.errors.EmptyDataError:
        st.error("The uploaded CSV file is empty.")
    except pd.errors.ParserError as exc:
        st.error(f"The uploaded file could not be parsed as CSV: {exc}")
    except Exception as exc:
        st.error(f"Could not write the Delta table: {exc}")

st.header("2. Current Table")
try:
    latest_df, latest_version = read_latest_table()
    if latest_version is None:
        st.info("No Delta table exists yet. Upload a CSV file to create version 0.")
    else:
        st.caption(f"Currently displaying latest Delta Lake version: {latest_version}")
        st.dataframe(latest_df, use_container_width=True)
except Exception as exc:
    st.error(f"Could not read the latest Delta table: {exc}")

st.header("3. Version History")
try:
    history_df, versions = get_history()
    if history_df.empty:
        st.info("No transaction history available.")
    else:
        st.dataframe(history_df, use_container_width=True)
except Exception as exc:
    st.error(f"Could not read Delta table history: {exc}")
    versions = []

st.header("4. Time Travel")
if not versions:
    st.info("Upload a CSV file before selecting a historical version.")
else:
    selected_version = st.selectbox(
        "Select a table version",
        options=versions,
        index=len(versions) - 1,
    )

    try:
        historical_df = read_table_version(selected_version)
        st.caption(f"Displaying historical Delta Lake version: {selected_version}")
        st.dataframe(historical_df, use_container_width=True)
    except Exception as exc:
        st.error(f"Could not read Delta Lake version {selected_version}: {exc}")

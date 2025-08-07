import streamlit as st
import pandas as pd
from datetime import datetime

# Streamlit app title
st.title("Energy Reading Validator")

# File uploader
uploaded_file = st.file_uploader("Upload Excel file", type=["xlsx"])

if uploaded_file is not None:
    # Read the Excel file
    df = pd.read_excel(uploaded_file, sheet_name="PivotData - 07-08-2025 09-46")
    
    # Initialize list to store results
    result_list = []
    
    # Identify the data columns (skip MPAN and Space, start from the third column)
    data_columns = df.columns[2:]  # Dynamically get all columns after MPAN and Space
    
    # Iterate through the dataframe, skipping the first two rows (headers)
    for index, row in df.iloc[2:].iterrows():
        mpan = row['MPAN']
        space = row['Space']
        
        # Check energy readings for all data columns
        for col in data_columns:
            energy_value = row[col]
            if pd.notna(energy_value) and energy_value != 48:
                # Convert date from column header to YYYYMMDD format
                date_str = col.replace(", ", " ")  # Remove comma for parsing
                try:
                    date_obj = datetime.strptime(date_str, "%A %B %d %Y")
                    formatted_date = date_obj.strftime("%Y%m%d")
                    
                    # Create MPAN_date pair
                    pair = f"{mpan}_{formatted_date}"
                    result_list.append(pair)
                except ValueError as e:
                    st.warning(f"Error parsing date {date_str} for MPAN {mpan}: {e}")
    
    # Display results
    if result_list:
        st.write("MPAN-Date pairs where energy reading is not 48:")
        output_text = "\n".join(result_list)
        st.text_area("Copy-paste this list:", output_text, height=300)
    else:
        st.write("All energy readings are 48 or no anomalies found.")

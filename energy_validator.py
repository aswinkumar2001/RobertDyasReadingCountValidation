import streamlit as st
import pandas as pd
from datetime import datetime
import io

# Streamlit app title
st.title("Energy Reading Validator")

# File uploader
uploaded_file = st.file_uploader("Upload Excel file", type=["xlsx"])

if uploaded_file is not None:
    # Read the Excel file with dynamic sheet detection
    excel_file = pd.ExcelFile(uploaded_file)
    sheet_name = st.selectbox("Select sheet", excel_file.sheet_names, index=0)
    df = pd.read_excel(uploaded_file, sheet_name=sheet_name)
    
    # Initialize list to store results
    result_data = []
    
    # Identify the data columns (skip MPAN and Space, start from the third column)
    data_columns = df.columns[2:]  # Dynamically get all columns after MPAN and Space
    
    # Iterate through the dataframe, skipping the first two rows (headers)
    for index, row in df.iloc[2:].iterrows():
        mpan = row['MPAN']
        space = row['Space']
        
        # Check energy readings for all data columns
        for col in data_columns:
            energy_value = row[col]
            # Check for NaN (null) or value not equal to 48
            if pd.isna(energy_value) or (pd.notna(energy_value) and energy_value != 48):
                # Convert date from column header to YYYYMMDD format
                date_str = col.replace(", ", " ")  # Remove comma for parsing
                try:
                    date_obj = datetime.strptime(date_str, "%A %B %d %Y")
                    formatted_date = date_obj.strftime("%Y%m%d")
                    
                    # Append result as a row (MPAN, DATE, Energy Value)
                    # Use energy_value directly, which will be NaN for null cases
                    result_data.append([mpan, formatted_date, energy_value])
                except ValueError as e:
                    st.warning(f"Error parsing date {date_str} for MPAN {mpan}: {e}")
    
    # Convert results to DataFrame
    if result_data:
        result_df = pd.DataFrame(result_data, columns=["MPAN", "DATE", "Energy Value"])
        
        # Create a download buffer
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            result_df.to_excel(writer, index=False, sheet_name="Anomalies")
        output.seek(0)
        
        # Provide download button
        st.write("Anomalies where energy reading is null or not 48:")
        st.download_button(
            label="Download Excel file",
            data=output,
            file_name="energy_anomalies.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    else:
        st.write("All energy readings are 48 or no anomalies (null values) found.")

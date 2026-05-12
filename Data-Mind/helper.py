import os
import glob
import datetime

import pytz
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st


# ---------------------------------------------------------------------------
# Supported Excel MIME sub-types
# ---------------------------------------------------------------------------
excel_type = [
    "vnd.ms-excel",
    "vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "vnd.oasis.opendocument.spreadsheet",
    "vnd.oasis.opendocument.text",
]


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------
def data(file, file_type, seperator=None):
    """Load a uploaded file into a DataFrame based on its MIME sub-type."""
    if file_type == "csv":
        return pd.read_csv(file)

    elif file_type in excel_type:
        return pd.read_excel(file)

    elif file_type == "plain":
        try:
            return pd.read_table(file, sep=seperator)
        except ValueError:
            st.info(
                "If you haven't typed the separator yet, don't worry — "
                "the error will go away once you enter a separator value and press Enter."
            )
            return None

    else:
        st.error(
            f"Unsupported file type: '{file_type}'. "
            "Please upload a CSV, TXT, XLS, XLSX, ODS, or ODT file."
        )
        return None


def seconddata(file, file_type, seperator=None):
    """
    Load a second uploaded file. Delegates entirely to `data()` to avoid
    duplicated logic.
    """
    return data(file, file_type, seperator)


# ---------------------------------------------------------------------------
# Column matching helper
# ---------------------------------------------------------------------------
def match_elements(list_a, list_b):
    """Return elements that appear in both list_a and list_b (preserves order of list_a)."""
    set_b = set(list_b)
    return [col for col in list_a if col in set_b]


# ---------------------------------------------------------------------------
# Download helper
# ---------------------------------------------------------------------------
def download_data(df, label):
    """Render a Streamlit download button for a DataFrame as CSV."""
    current_time = datetime.datetime.now(pytz.timezone("Asia/Kolkata"))
    timestamp = "{}.{}-{}-{}".format(
        current_time.date(),
        current_time.hour,
        current_time.minute,
        current_time.second,
    )
    # FIX: index=False prevents a spurious unnamed index column in the export
    return st.download_button(
        label="Download {} data as CSV".format(label),
        data=df.to_csv(index=False),
        file_name="{}{}.csv".format(label, timestamp),
        mime="text/csv",
        help="Click to download your {} CSV file.".format(label),
    )


# ---------------------------------------------------------------------------
# Dataset description
# ---------------------------------------------------------------------------
def describe(df):
    """
    Return a tuple of summary statistics and metadata for the given DataFrame.
    No global variables are used.
    """
    num_category = [col for col in df.columns if df[col].dtype != "O"]
    str_category = [col for col in df.columns if df[col].dtype == "O"]
    column_with_null_values = list(df.columns[df.isnull().any()])

    return (
        df.describe(),          # 0 – statistical description
        df.shape,               # 1 – (rows, cols)
        df.columns,             # 2 – all column names
        num_category,           # 3 – numeric column names
        str_category,           # 4 – string/object column names
        df.isnull().sum(),      # 5 – null counts per column
        df.dtypes.astype("str"),# 6 – dtype per column
        df.nunique(),           # 7 – unique value counts
        str_category,           # 8 – string columns (repeated for legacy callers)
        column_with_null_values,# 9 – columns that have at least one null
    )


# ---------------------------------------------------------------------------
# Outlier plots
# ---------------------------------------------------------------------------
def outliers(df, num_category_outliers):
    """
    Generate box-plot images for each selected numeric column.
    Images are saved to the temp/ directory and a list of paths is returned.
    """
    # FIX: ensure the temp directory exists before writing to it
    os.makedirs("temp", exist_ok=True)

    flierprops = dict(
        marker="o",
        markerfacecolor="purple",
        markersize=6,
        linestyle="none",
        markeredgecolor="black",
    )

    path_list = []
    for i, column in enumerate(num_category_outliers):
        fig, ax = plt.subplots(figsize=(6, 2))
        ax.set_xlim(df[column].min(), df[column].max())
        ax.set_title("Checking Outliers for {} Column".format(column))
        sns.boxplot(x=column, data=df, flierprops=flierprops, ax=ax)

        path = "temp/pic{}.png".format(i)
        fig.savefig(path, bbox_inches="tight")
        plt.close(fig)
        path_list.append(path)

    return path_list


# ---------------------------------------------------------------------------
# Drop helpers
# ---------------------------------------------------------------------------
def drop_items(df, selected_columns):
    """Drop the specified columns from the DataFrame."""
    return df.drop(columns=selected_columns, axis=1)


def filter_data(df, selected_column, selected_values):
    """Remove rows where selected_column matches any value in selected_values."""
    if not selected_values:
        return df
    return df[~df[selected_column].isin(selected_values)]


def num_filter_data(df, start_value, end_value, column, param):
    """
    Filter rows based on a numeric range.

    FIX: The original used range() which only works for integers and
    raises a TypeError on float columns. Replaced with pandas .between()
    which handles both int and float columns correctly.

    FIX: Added fallback return so the function never returns an undefined
    variable when column is not in num_category.
    """
    start_value = float(start_value)
    end_value = float(end_value)

    mask = df[column].between(start_value, end_value, inclusive="both")

    if param == "Delete data inside the range":
        return df[~mask]
    else:  # "Delete data outside the range" / keep inside range
        return df[mask]


# ---------------------------------------------------------------------------
# Rename columns
# ---------------------------------------------------------------------------
def rename_columns(df, column_names):
    """Rename DataFrame columns using the provided mapping dict."""
    return df.rename(columns=column_names)


# ---------------------------------------------------------------------------
# Missing value handling
# ---------------------------------------------------------------------------
def handling_missing_values(df, option_type, dict_value=None):
    """
    Handle missing values according to the selected option.

    FIX: Corrected the option string to match the updated label in app.py:
         'Only Drop Rows that contains all null values'
         (was 'contanines' — a typo that caused this branch to never execute).
    """
    if option_type == "Drop all null value rows":
        return df.dropna()

    elif option_type == "Only Drop Rows that contains all null values":
        return df.dropna(how="all")

    elif option_type == "Filling in Missing Values":
        if dict_value:
            return df.fillna(dict_value)
        else:
            st.warning("No fill values provided. Returning original data.")
            return df

    else:
        st.warning(f"Unknown option '{option_type}'. Returning original data.")
        return df


# ---------------------------------------------------------------------------
# Data wrangling (merge / concatenate)
# ---------------------------------------------------------------------------
def data_wrangling(data1, data2, key, usertype):
    """
    Merge or concatenate two DataFrames.

    Merging: joins on a common key and drops duplicate suffix columns.
    Concatenating: stacks rows from both DataFrames, resetting the index.
    """
    if usertype == "Merging On Index":
        # Guard: if no key selected, try to find common columns automatically
        if not key:
            common_cols = list(set(data1.columns) & set(data2.columns))
            if not common_cols:
                st.error(
                    "No common columns found between the two datasets. "
                    "Please select a valid merge key column."
                )
                return data1
            key = common_cols[0]

        # Guard: ensure the selected key exists in both DataFrames
        if key not in data1.columns or key not in data2.columns:
            st.error(
                f"Merge key '{key}' not found in both datasets. "
                "Please select a column that exists in both files."
            )
            return data1

        merged = pd.merge(data1, data2, on=key, suffixes=("_extra", "_extra0"))
        # Drop the duplicate columns introduced by the merge suffixes
        cols_to_drop = [c for c in merged.columns if "_extra" in c]
        return merged.drop(columns=cols_to_drop)

    elif usertype == "Concatenating On Axis":
        return pd.concat([data1, data2], ignore_index=True)

    else:
        st.error(f"Unknown wrangling type: '{usertype}'.")
        return data1


# ---------------------------------------------------------------------------
# Cache / temp file cleanup
# ---------------------------------------------------------------------------
def clear_image_cache():
    """Delete all PNG files saved to the temp/ directory."""
    for file_path in glob.glob("temp/*.png"):
        os.remove(file_path)
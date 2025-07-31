import pandas as pd
import numpy as np


def process_csv (file_path):
    """
    Processes the car data CSV file and saves the modified version.

    Parameters:
    file_path (str): Path to the original CSV file.

    Returns:
    tuple: (original_stats, modified_stats) where each is a list containing:
        - Number of rows
        - Number of columns
        - Number of unique Make entries
        - Number of entries from 2009
        - Average Price of "Impala" Model (rounded)
        - Average Price of "Integra" Model (rounded)
        - Model with the fewest "Midsize" cars
    """

    # Load the dataset
    df = pd.read_csv(file_path)

    # ✅ Step 1: Drop Unwanted Columns
    columns_to_remove = ["Engine Fuel Type", "Market Category", "Number of Doors", "Vehicle Size"]
    df.drop(columns=columns_to_remove, inplace=True, errors="ignore")

    # ✅ Step 2: Remove Rows Where Make is Ford, Kia, or Lotus
    df = df[~df["Make"].isin(["Ford", "Kia", "Lotus"])]

    # ✅ Step 3: Remove Duplicates
    df.drop_duplicates(inplace=True)

    # ✅ Step 4: Rename Columns
    column_renaming = {
        "Engine HP": "HP",
        "Engine Cylinders": "Cylinders",
        "Transmission Type": "Transmission",
        "Driven_Wheels": "Drive Mode",
        "highway MPG": "MPG-H",
        "city mpg": "MPG-C",
        "MSRP": "Price"
    }
    df.rename(columns=column_renaming, inplace=True)

    # ✅ Step 5: Fill Missing HP Values with Median
    if "HP" in df.columns:
        df["HP"].fillna(df["HP"].median(), inplace=True)

    # ✅ Step 6: Drop Rows with Any Remaining Missing Values
    df.dropna(inplace=True)

    # ✅ Step 7: Create "HP_Type" Column
    df["HP_Type"] = np.where(df["HP"] >= 300, "high", "low")

    # ✅ Step 8: Create "Price_class" Column
    df["Price_class"] = pd.cut(df["Price"],
                               bins=[0, 29999, 49999, float("inf")],
                               labels=["low", "mid", "high"],
                               right=False)

    # ✅ Step 9: Round "Price" to Nearest 100
    df["Price"] = df["Price"].round(-2)

    # ✅ Step 10: Keep Only Cars Made After Year 2000
    df = df[df["Year"] > 2000]

    # ✅ Step 11: Keep Only Unique Makes with Entries Between 55 and 300
    make_counts = df["Make"].value_counts()
    valid_makes = make_counts[(make_counts > 55) & (make_counts < 300)].index
    df = df[df["Make"].isin(valid_makes)]

    # ✅ Save Processed Data
    output_path = file_path.replace("cardata.csv", "cardata_modified.csv")
    df.to_csv(output_path, index=False)

    # ✅ Compute Statistics
    def compute_statistics (data):
        return [
            len(data),  # Number of rows
            len(data.columns),  # Number of columns
            data["Make"].nunique(),  # Unique Makes
            len(data[data["Year"] == 2009]),  # Entries from 2009
            round(data[data["Model"] == "Impala"]["Price"].mean(), 2) if "Impala" in data["Model"].values else "0.00",
            round(data[data["Model"] == "Integra"]["Price"].mean(), 2) if "Integra" in data["Model"].values else "0.00",
            data[data["Vehicle Style"] == "Midsize"].groupby("Model").size().idxmin() if "Midsize" in data[
                "Vehicle Style"].values else "N/A"
        ]

    # ✅ Return statistics
    return compute_statistics(pd.read_csv(file_path)), compute_statistics(df)

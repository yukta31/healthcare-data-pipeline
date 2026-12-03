import pandas as pd

# Read both CSV files from the data folder
hospitals = pd.read_csv("data/hospital_general_information.csv", dtype=str)
care = pd.read_csv("data/timely_effective_care.csv", dtype=str)

# How big is each file? (rows, columns)
print("Hospitals:", hospitals.shape)
print("Timely care:", care.shape)

# What columns does each file have?
print("\nHospital columns:")
print(list(hospitals.columns))

print("\nTimely care columns:")
print(list(care.columns))

# Look at the first 3 rows of each
print("\nHospitals sample:")
print(hospitals.head(3))

print("\nTimely care sample:")
print(care.head(3))
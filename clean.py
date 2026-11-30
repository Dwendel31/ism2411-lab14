
# ISM2411 Lab 14 - Clean a Messy Sales CSV
# Name: Dylan Wendel
#
# SELF-ASSESSMENT
#
# 1. Filling missing values feels the most ambiguous because the
#    average may not accurately represent the missing information.
#    I would want to know why the data is missing and whether the
#    average is a reasonable replacement.
#
# 2. My comments explain why I made each cleaning decision.
#    I explain that missing identifiers are dropped because they
#    are essential for identifying and tracking orders.
#
# 3. The most surprising thing was the quantity_sold value of 9999.
#    It is a placeholder rather than a realistic order quantity.
#    I also noticed negative revenues, which represent customer returns.


import pandas as pd


# EXERCISE 1: Inspect

df = pd.read_csv('data/messy_sales.csv')

print("\nEXERCISE 1: INSPECT")
df.info()
print(df.isnull().sum())

# Data quality issues:
# 1. Some columns contain missing values.
# 2. Unit prices contain dollar signs and commas, so they
#    may be stored as text instead of numbers.
# 3. Order dates contain inconsistent formats and invalid
#    entries such as TBD.
# 4. Some quantity values contain unrealistic placeholders.


# EXERCISE 2: Standardize column names

df.columns = df.columns.str.lower().str.replace(' ', '_')

print("\nEXERCISE 2: STANDARDIZE COLUMN NAMES")
print(df.columns.tolist())


# EXERCISE 3: Handle missing values

print("\nEXERCISE 3: HANDLE MISSING VALUES")
print("Shape before cleaning:", df.shape)

# Convert quantity_sold to numeric so missing or invalid
# quantities can be identified and handled.
df['quantity_sold'] = pd.to_numeric(df['quantity_sold'], errors='coerce')

# Fill missing numeric values with their column means.
# The mean is used to preserve rows when only a numeric value
# is missing and the missing amount is relatively small.
numeric_columns = df.select_dtypes(include='number').columns

for column in numeric_columns:
    df[column] = df[column].fillna(df[column].mean())

# Drop rows missing order_id or order_date because these
# identifiers are essential for tracking an order.
df = df.dropna(subset=['order_id', 'order_date'])

print("Shape after cleaning:", df.shape)
print(df.isnull().sum())


# EXERCISE 4: Fix types

print("\nEXERCISE 4: FIX TYPES")

# Convert order_date to datetime.
# Invalid dates become NaT so they can be identified.
df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')

print("Number of invalid dates:", df['order_date'].isna().sum())

# Remove dollar signs and commas before converting prices to floats.
# This also correctly handles negative prices such as -$45.00.
df['unit_price'] = (
    df['unit_price']
    .astype(str)
    .str.replace('$', '', regex=False)
    .str.replace(',', '', regex=False)
)

df['unit_price'] = pd.to_numeric(df['unit_price'], errors='coerce')

# Fill missing prices with the mean because price is numeric.
df['unit_price'] = df['unit_price'].fillna(df['unit_price'].mean())

# Convert unit_price to float.
df['unit_price'] = df['unit_price'].astype(float)

# Fill any missing quantities and convert them to integers.
df['quantity_sold'] = df['quantity_sold'].fillna(
    df['quantity_sold'].mean()
)
df['quantity_sold'] = df['quantity_sold'].astype(int)

# Calculate revenue for each order.
df['revenue'] = (
    df['unit_price'] * df['quantity_sold']
).round(2)

print(df.dtypes)


# EXERCISE 5: Check duplicates

print("\nEXERCISE 5: CHECK DUPLICATES")

print("Duplicate rows:", df.duplicated().sum())

# Remove duplicate rows so orders are not counted more than once.
df = df.drop_duplicates()

print("Shape after removing duplicates:", df.shape)


# EXERCISE 6: Describe

print("\nEXERCISE 6: DESCRIBE")
print(df.describe())

# Suspicious statistics:
# 1. A quantity_sold of 9999 is unrealistic and is a placeholder,
#    not a real customer order. These rows should be removed.
# 2. Negative revenue may look unusual, but it represents returns
#    and refunds, so those values should be kept.
# 3. A large difference between the mean and median revenue may
#    indicate unusually large orders.

# Remove the clearly incorrect placeholder quantity.
# Keep negative revenue because it represents real customer returns.
df = df[df['quantity_sold'] != 9999]

print("Shape after removing placeholder quantities:", df.shape)


# EXERCISE 7: Save

print("\nEXERCISE 7: SAVE")

# Save the cleaned DataFrame without the index.
df.to_csv('data/clean_sales.csv', index=False)

# Reload the CSV normally to inspect its types.
cleaned = pd.read_csv('data/clean_sales.csv')

print("\nCSV reloaded normally:")
cleaned.info()

# Reload the CSV while parsing order_date as a datetime.
cleaned = pd.read_csv(
    'data/clean_sales.csv',
    parse_dates=['order_date']
)

print("\nCSV reloaded with dates:")
cleaned.info()

print("\nCleaned CSV saved successfully!")

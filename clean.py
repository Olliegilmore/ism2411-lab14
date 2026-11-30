
# ISM2411 Lab 14 - Clean a Messy Sales CSV

# Self-Assessment

# 1. I think filling missing values is the most ambiguous
# decision because replacing a missing value with an average
# could affect the accuracy of the data. I would want to know
# why the value is missing and whether there is a way to find
# the original value before replacing it.

# 2. My comments explain why each cleaning decision was made.
# This allows someone who is unfamiliar with the dataset to
# understand why certain values were filled, removed, or kept.

# 3. The most surprising issue described in this dataset is
# the quantity of 9999. A single incorrect quantity can have
# a significant impact on the total revenue and average sales.
# Negative revenue, however, can represent legitimate returns.


import pandas as pd

# Exercise 1 - Inspect
print("\nExercise 1 - Inspect")

df = pd.read_csv('data/messy_sales.csv')

df.info()
print(df.isnull().sum())

# Data quality issues identified in the lab:
# 1. Unit Price contains currency symbols and commas, causing
#    prices to be stored as text instead of floats.
# 2. Order Date contains inconsistent date formats and invalid
#    values such as TBD instead of valid dates.
# 3. Quantity Sold contains a placeholder value of 9999,
#    which does not represent an actual order.

print("\nMissing value percentages:")
print((df.isnull().mean() * 100).round(2))


# Exercise 2 - Standardize column names
print("\nExercise 2 - Standardize column names")

df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')

print(df.columns.tolist())


# Exercise 3 - Handle missing values
print("\nExercise 3 - Handle missing values")

print("Shape before cleaning:", df.shape)

# Rows missing an order ID or order date are removed because
# these values are essential for identifying and tracking orders.

df = df.dropna(subset=['order_id', 'order_date']).copy()

# Remove currency formatting so prices can be treated as numbers.

df['unit_price'] = pd.to_numeric(
    df['unit_price'].astype(str)
    .str.replace('$', '', regex=False)
    .str.replace(',', '', regex=False),
    errors='coerce'
)

df['quantity_sold'] = pd.to_numeric(
    df['quantity_sold'], errors='coerce'
)

# Missing prices are filled with the mean to preserve orders
# that would otherwise be removed due to missing information.

df['unit_price'] = df['unit_price'].fillna(
    df['unit_price'].mean()
)

# Missing quantities are filled with the mean of valid
# quantities, excluding the known placeholder of 9999.
# The mean is rounded because quantities must be whole numbers.

quantity_mean = df.loc[
    df['quantity_sold'] != 9999, 'quantity_sold'
].mean()

df['quantity_sold'] = df['quantity_sold'].fillna(
    round(quantity_mean)
)

print("Shape after cleaning:", df.shape)
print(df.isnull().sum())


# Exercise 4 - Fix types
print("\nExercise 4 - Fix types")

original_dates = df['order_date'].copy()

df['order_date'] = pd.to_datetime(
    original_dates, errors='coerce'
)

print("Dates converted to NaT:",
      df['order_date'].isna().sum())

# Recover valid dates that were written in a different format
# so legitimate orders are not unnecessarily removed.

invalid_dates = df['order_date'].isna()

df.loc[invalid_dates, 'order_date'] = pd.to_datetime(
    original_dates[invalid_dates],
    format='mixed',
    errors='coerce'
)

print("Invalid dates remaining:",
      df['order_date'].isna().sum())

# Remove dates that are still invalid because an order
# without a valid date cannot be accurately analyzed.

df = df.dropna(subset=['order_date']).copy()

df['unit_price'] = df['unit_price'].astype(float)
df['quantity_sold'] = df['quantity_sold'].astype(int)

df['revenue'] = (
    df['unit_price'] * df['quantity_sold']
).round(2)

print(df.dtypes)


# Exercise 5 - Check duplicates
print("\nExercise 5 - Check duplicates")

print("Duplicate rows:", df.duplicated().sum())

# Duplicate rows are removed to prevent the same order
# from being counted more than once.

df = df.drop_duplicates()

print("Shape after removing duplicates:", df.shape)


# Exercise 6 - Describe
print("\nExercise 6 - Describe")

print(df.describe())

# Suspicious statistic 1:
# A negative minimum revenue may appear incorrect, but it
# represents money returned to customers. These values
# should remain because they affect actual business revenue.

# Suspicious statistic 2:
# A maximum quantity of 9999 is unusually high because it
# represents a placeholder rather than an actual purchase.
# Keeping these rows would inflate revenue and average sales.

print("Minimum revenue:", df['revenue'].min())
print("Maximum quantity:", df['quantity_sold'].max())

print("Placeholder rows:",
      (df['quantity_sold'] == 9999).sum())

df = df[df['quantity_sold'] != 9999].copy()

print("Shape after removing placeholders:", df.shape)

print("\nUpdated statistics:")
print(df.describe())


# Exercise 7 - Save
print("\nExercise 7 - Save")

df.to_csv('data/clean_sales.csv', index=False)

# Reload without specifying date types.

reloaded = pd.read_csv('data/clean_sales.csv')

print("\nReloaded without parse_dates:")
reloaded.info()

# Reload with parse_dates to restore the datetime type.

reloaded = pd.read_csv(
    'data/clean_sales.csv',
    parse_dates=['order_date']
)

print("\nReloaded with parse_dates:")
reloaded.info()

print("\nFinal shape:", reloaded.shape)
print("Successfully saved data/clean_sales.csv")

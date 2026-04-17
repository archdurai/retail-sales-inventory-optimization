import pandas as pd

# Load dataset from CSV file
df = pd.read_csv("samplesuperstore.csv")

# Convert 'Order Date' column from string to datetime format
df['Order Date'] = pd.to_datetime(df['Order Date'])

# Display first 5 rows to understand structure
print(df.head())

# Check for missing values in each column
print("\nNull values:\n", df.isnull().sum())


# -------------------------------
# CREATE TIME FEATURES
# -------------------------------

# Extract Year, Month, Day from Order Date for time-based analysis
df['Year'] = df['Order Date'].dt.year
df['Month'] = df['Order Date'].dt.month
df['Day'] = df['Order Date'].dt.day

# Preview new time-based columns
print(df[['Order Date', 'Year', 'Month', 'Day']].head())


# -------------------------------
# SALES ANALYSIS (CORE FOUNDATION)
# -------------------------------

# 1. Monthly Sales Trend
# Group data by Year & Month and calculate total sales
monthly_sales = df.groupby(['Year', 'Month'])['Sales'].sum().reset_index()

print("\nMonthly Sales:\n", monthly_sales.head())


# 2. Top Products by Sales
# Identify top 10 products generating highest revenue
top_products = df.groupby('Product Name')['Sales'].sum().sort_values(ascending=False).head(10)

print("\nTop Products:\n", top_products)


# 3. Worst Products by Profit
# Identify products with lowest (negative) profit
low_products = df.groupby('Product Name')['Profit'].sum().sort_values().head(10)

print("\nLow Performing Products:\n", low_products)


# -------------------------------
# DEMAND ESTIMATION
# -------------------------------

# Sort dataset by date to maintain time sequence
df = df.sort_values('Order Date')

# Calculate rolling average demand (7-day window) per product
df['Demand'] = df.groupby('Product Name')['Quantity']\
    .transform(lambda x: x.rolling(7, min_periods=1).mean())

# Preview demand calculation
print(df[['Product Name', 'Quantity', 'Demand']].head(10))


# -------------------------------
# ADD INVENTORY (SIMULATED DATA)
# -------------------------------

import numpy as np

# Set seed for reproducibility
np.random.seed(42)

# Generate random inventory values between 10 and 100
df['Inventory'] = np.random.randint(10, 100, size=len(df))

# Preview inventory values
print(df[['Product Name', 'Demand', 'Inventory']].head(10))


# -------------------------------
# BUILD RECOMMENDATION ENGINE (ROW LEVEL)
# -------------------------------

# Rule-based recommendation system for each transaction
def recommend(row):
    if row['Profit'] < 0:
        return "Stop Product"
    elif row['Demand'] > 5 and row['Inventory'] < 20:
        return "Restock"
    elif row['Demand'] < 2 and row['Inventory'] > 50:
        return "Reduce Stock"
    else:
        return "Maintain"

# Apply recommendation logic row-wise
df['Recommendation'] = df.apply(recommend, axis=1)

# Preview recommendation output
print(df[['Product Name', 'Demand', 'Inventory', 'Profit', 'Recommendation']].head(10))


# -------------------------------
# PRODUCT-LEVEL AGGREGATION
# -------------------------------

# Aggregate data at product level for business decision-making
product_summary = df.groupby('Product Name').agg({
    'Demand': 'mean',       # average demand
    'Inventory': 'mean',    # average inventory
    'Profit': 'sum',        # total profit
    'Sales': 'sum'          # total sales
}).reset_index()


# -------------------------------
# INITIAL PRODUCT-LEVEL RECOMMENDATION
# -------------------------------

# Basic rule-based logic at product level
def final_recommend(row):
    if row['Profit'] < 0:
        return "Drop Product"
    elif row['Demand'] > 4 and row['Inventory'] < 30:
        return "Increase Stock"
    elif row['Demand'] < 2 and row['Inventory'] > 60:
        return "Reduce Stock"
    else:
        return "Maintain"

# Apply initial recommendation logic
product_summary['Final Recommendation'] = product_summary.apply(final_recommend, axis=1)

print(product_summary.head(10))


# -------------------------------
# IMPROVED RECOMMENDATION LOGIC (RULE-BASED)
# -------------------------------

def final_recommend(row):
    if row['Profit'] < 0:
        return "Drop Product"

    elif row['Demand'] >= 5 and row['Inventory'] < 40:
        return "Increase Stock"

    elif row['Demand'] <= 2 and row['Inventory'] > 60:
        return "Reduce Stock"

    elif row['Profit'] > 500 and row['Demand'] > 3:
        return "High Priority Product"

    else:
        return "Maintain"
    

# Save current dataset to CSV for Power BI use
product_summary.to_csv("final_recommendations.csv", index=False)


# -------------------------------
# DATA-DRIVEN THRESHOLDS (PERCENTILE BASED)
# -------------------------------

# Calculate percentile thresholds for dynamic decision-making
demand_high = product_summary['Demand'].quantile(0.75)
demand_low = product_summary['Demand'].quantile(0.25)

inventory_high = product_summary['Inventory'].quantile(0.75)
inventory_low = product_summary['Inventory'].quantile(0.25)

profit_high = product_summary['Profit'].quantile(0.75)


# -------------------------------
# FINAL SMART RECOMMENDATION SYSTEM
# -------------------------------

def final_recommend(row):
    if row['Profit'] < 0:
        return "Drop Product"

    elif row['Demand'] >= demand_high and row['Inventory'] <= inventory_low:
        return "Increase Stock"

    elif row['Demand'] <= demand_low and row['Inventory'] >= inventory_high:
        return "Reduce Stock"

    elif row['Profit'] >= profit_high:
        return "High Profit Product"

    else:
        return "Maintain"


# Show distribution of recommendations
print(product_summary['Final Recommendation'].value_counts())

# Also return counts (for analysis)
product_summary['Final Recommendation'].value_counts()


# Export final dataset again after updates
product_summary.to_csv("final_recommendations.csv", index=False)
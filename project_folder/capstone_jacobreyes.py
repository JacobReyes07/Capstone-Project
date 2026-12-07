"""
ISM2411 Capstone — capstone_accounting(1).csv Analysis
Author: Jacob Reyes
Date:   December 6, 2026

Business Questions:
  1. Which vendors and terms get paid late most often?
  2. Which departments spend the most, and on what?
  3. Does spending jump at the start or end of the year?

AI Disclosure: Ai was used for explaining error codes and explaining how parts of the skeleton code work.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ── 1. LOAD ───────────────────────────────────────────────────
df = pd.read_csv("project_folder/data/capstone_accounting.csv") # ← your dataset's file
print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())
print(df.describe())
print(f"Duplicated Rows: {df.duplicated().sum()}")
print(f"Vendor unique values: {df['Vendor'].value_counts()}")
print(f"Expense Category unique values: {df['Expense Category'].value_counts()}")
print(f"Department unique values: {df['Department'].value_counts()}")
print(f"Payment Terms unique values: {df['Payment Terms'].value_counts()}")
# 3 column names have spaces, all columns have capital letters, amounts have $ and , in them and are stored as strings instead of floats.
# 29 invoice date, 103 department, and 96 days to pay values are null. Highest days to pay value is 9999, a typo. 40 duplicated rows. Many expense categories are written unconventionally (All capitalized, all lowercase, and leading spaces).
# ── 2. CLEAN ──────────────────────────────────────────────────
# Document every decision with a comment explaining WHY.

# Standardize column names
df.columns = df.columns.str.lower().str.replace(" ", "_") # replaces spaces with underscores which makes the column names usable with python.

# Convert invoice_date to datetime, and any errors to "coerce" to set invalid parsing as NaT.
df["invoice_date"] = pd.to_datetime(df["invoice_date"], errors="coerce")

# Drop any missing dates because they cannot be used to sort by.
df = df.dropna(subset=["invoice_date"])

# Fix amount: strip "$" and ",", convert to float. This allows python to see amount values as numbers which is needed to do math with them.
df["amount"] = df["amount"].str.replace("$", "", regex=False)
df["amount"] = df["amount"].str.replace(",", "", regex=False).astype(float)

# Remove impossible values that describe() reveals
# Reason: a days_to_pay of 9999 is a placeholder someone typed, not a real value.
df = df[df["days_to_pay"] != 9999]

# Fill missing days_to_pay with median. This way the null days_to_pay values do not affect the average in calculations.
df["days_to_pay"] = df["days_to_pay"].fillna(df["days_to_pay"].median())

# Fix category typos: case and spaces first, then the misspellings
# that value_counts() shows. Gets rid of all the repeated misspellings and typos in expense_category
# and replaces them with the correct category.
df["expense_category"] = df["expense_category"].str.strip().str.title()
df["expense_category"] = df["expense_category"].replace(
    {"Office Suplies": "Office Supplies", "Sofware": "Software"}
)

# Replace null department values with "Unknown" so they can be grouped together.
df["department"] = df["department"].fillna("Unknown")

# Remove duplicates because a duplicate row is the same invoice being sent twice.
df = df.drop_duplicates()

# Print the cleaned shape.
print("Clean shape:", df.shape)

# ── 3. DERIVED COLUMNS ────────────────────────────────────────
df["month"] = df["invoice_date"].dt.month # Adds a column with the month.
df["quarter"] = df["invoice_date"].dt.quarter # Adds a column with the quarter.
df["payment_days"] = df["payment_terms"]
df["payment_days"] = df["payment_days"].replace( # Adds a column with the amount of days allowed by the
    {"Net 60" : 60, "Net 30": 30, "Net 15" : 15} # payment terms as an integer.
)
df["late"] = (df["days_to_pay"] > df["payment_days"]) # Adds a column with a boolean value for if the payment was late.

# ── 4. DESCRIPTIVE SUMMARY ───────────────────────────────────
print("\nDescriptive stats (clean):")
print(df.describe()) # Shows decriptive stats of the cleaned dataframe.
print("\nTotal spending by department:")
print(df.groupby("department")["amount"].sum().sort_values(ascending=False)) # Shows the total dollar amount of all the invoices combined.

# ── 5. BUSINESS QUESTION 1 ────────────────────────────────────
# Which vendors and terms get paid late most often
late_most_often = (df.groupby("vendor")['late'].mean().sort_values(ascending=False).reset_index())
print("Vendors who were paid late most often")
print(late_most_often)

most_late_terms = (df.groupby("payment_terms")["late"].mean().sort_values(ascending= False).reset_index())
print("Payment terms which were paid late most often")
print(most_late_terms)
# [Your chart code here — with title, axis labels, savefig, show]
plt.figure(figsize = (10, 8))
plt.bar(late_most_often['vendor'], late_most_often['late'])
plt.title('Vendors who were paid late the most')
plt.xlabel('Vendors')
plt.ylabel('Late Payments % (/100)')
plt.tight_layout()
plt.savefig('project_folder/charts/late_payments.png', dpi=150, bbox_inches="tight")
plt.show()
# [Write a one-sentence finding in a comment]

# Payments to Suncoast Travel Group are late 66.29% of the time.
# ── 6. BUSINESS QUESTION 2 ────────────────────────────────────
# Which departments spend the most and on what?
highest_spending = (df.groupby('department')['amount'].sum().sort_values(ascending=True).reset_index())
print('Total spending by departments:')
print(highest_spending)
plt.figure(figsize=(12,6))
plt.bar(highest_spending['department'], highest_spending['amount'])
plt.title('Total spending by department')
plt.xlabel('Departments')
plt.ylabel('Total spending (in millions of $)')
plt.tight_layout()
plt.savefig('project_folder/charts/invoice_totals_by_departments.png', dpi=150, bbox_inches="tight")
plt.show()
# Information Technology spends the most at $4,816,718.72 which is $1,016,042.28 more than the
# second highest spending department.
# ── 7. BUSINESS QUESTION 3 ────────────────────────────────────
# Does spending jump at the start or end of the year?
# [Analysis + chart]
spending_trends = df.groupby('quarter')['amount'].sum().reset_index()
print('Spending per quarter')
print(spending_trends)
plt.figure(figsize=(10,6))
plt.bar(spending_trends['quarter'], spending_trends['amount'])
plt.title('Total spending per quarter')
plt.xlabel('Quarter')
plt.ylabel('Spending (in millions of $)')
plt.tight_layout()
plt.savefig('project_folder/charts/quarterly_spending.png', dpi=150, bbox_inches = 'tight')
plt.show()

# Quarter 1 is the highest spending quarter at $5,928,711.32 or 30.17% of all spending.
# ── 8. SAVE CLEAN DATA ────────────────────────────────────────
df.to_csv("project_folder/data/clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")
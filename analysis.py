
"""
ISM2411 Capstone — capstone_finance.csv Analysis
Author: Samantha Fernandez
Date:   [Submission Date]

Business Questions:
  1. What business types borrow the most money?
  2. Do businesses that borrow more money make more profit?
  3. Do businesses with lower credit scores have a harder time paying off their loans?

AI Disclosure: I used ChatGPT to help me develop my business questions, set up my repository and files, and analyze the data.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ── 1. LOAD ───────────────────────────────────────────────────
DATA_FILE = "capstone_finance.csv"   # ← your dataset's file
df = pd.read_csv(DATA_FILE)
print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())

# ── 2. CLEAN ──────────────────────────────────────────────────
# Document every decision with a comment explaining WHY.

df.columns=df.columns.str.lower().str.replace(" ", "_")
# This standardizes the columns names

df=df.dropna(subset=["loan_id"])
# This dropped the rows that are missing essential identifiers because every analysis needs a valid loan number

df["application_date"]=pd.to_datetime(df["application_date"], errors="coerce")
# This allows dates to be used in the future time related anaylsis's

df["loan_amount"]=df["loan_amount"].str.replace("$", "", regex=False)
df["loan_amount"] = df["loan_amount"].str.replace(",", "", regex=False).astype(float)
# This converts the loan amounts to floats and removes "$" and ","

df["profit"]=df["profit"].str.replace("$", "", regex=False)
df["profit"]=df["profit"].str.replace(",", "", regex=False).astype(float)
# This also removes "$" and "," from profit and converts the values to floats

df["industry"]=df["industry"].str.strip().str.title()
df["industry"]=df["industry"].replace({
    "Resturants": "Restaurants",
    "Constrction": "Construction"
 }) 
# Standardizes the industry names for inconsistent capitalization and spelling causes the same industry to be counted seperately

df["region"]=df["region"].str.strip().str.title()
df["region"]=df["region"].fillna("Unknown")
#Standardizes the region names and points out missing regions because missing locations can skew results do to it being assinged to a guessed region

df["loan_status"]=df["loan_status"].str.strip().str.title()
# Standardizes loan status names for inconsistent capitalization and spelling causes the same loan status to be counted seperately

df.loc[df["employees"]==9999, "employees"]=float("nan")
# Investigates outlier employee counts because 9999 appears to be an invalid placeholder

df=df.drop_duplicates(subset=["loan_id"], keep="first")
print("\nClean shape:", df.shape)
print("\nMissing values after cleaning:")
print(df.isnull().sum())
# Removes duplicate loans because each loan ID should have one loan record

# ── 3. DERIVED COLUMNS ────────────────────────────────────────

df["month"] = df["application_date"].dt.month
df["quarter"] = df["application_date"].dt.quarter
# Creates month and quarter columns from the application dates

df["is_default"] = (df["loan_status"] == "Default").astype(int)
# Creates a column to indicate defaulted loans

# ── 4. DESCRIPTIVE SUMMARY ───────────────────────────────────
print("\nDescriptive stats (clean):")
print(df.describe())
print("\nAverage loan amount by industry:")
print(df.groupby("industry")["loan_amount"].mean().sort_values(ascending=False))
print("\nLoan counts by status:")
print(df["loan_status"].value_counts())


# ── 5. BUSINESS QUESTION 1 ────────────────────────────────────
# What business types borrow the most money?
industry_loans=df.groupby("industry")["loan_amount"].mean().sort_values(ascending=False)
print("\nAverage loan amount by industry:")
print(industry_loans)

plt.figure(figsize=(10, 6))
industry_loans.plot(kind="bar")

plt.title("Average loan amount by industry")
plt.xlabel("Industry")
plt.ylabel("Average loan amount ($)")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig("visualizations/question1_industry_loans.png")
plt.show()
# Healthcare has the highest average loan of 105367.42 in all the industries



# ── 6. BUSINESS QUESTION 2 ────────────────────────────────────
# Do businesses that borrow more money make more profits?

print("\nAverage profit by loan amount:")
df["loan_group"]=pd.qcut(df['loan_amount'], 4, labels=[
    'Lowest loans',
    'Lower-middle loans',
    'Upper-middle loans',
    'Highest loans'
])

profit_by_loan=df.groupby('loan_group', observed=False)["profit"].mean()
print("\nAverage profit by loan amount:")
print(profit_by_loan.round(2).to_string())

plt.figure(figsize=(10, 6))
profit_by_loan.plot(kind="bar")
plt.title("Average profit by loan")
plt.xlabel("Loan amount group")
plt.ylabel("Average profit ($)")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("visualizations/question2_profit_by_loan.png")
plt.show()

# Businesses with the highest loan amounts had the highest profits, but the relationship wasnt consistent across all of the loan groups.



# ── 7. BUSINESS QUESTION 3 ────────────────────────────────────
# Do businesses with lower credit scores have a harder time paying off their loans?

credit_by_status=df.groupby('loan_status')['credit_score'].mean().sort_values()

print("\nAverage credit score by loan status:")
print(credit_by_status.round(2).to_string())

plt.figure(figsize=(10, 6))
credit_by_status.plot(kind="bar")
plt.title('Average credit score by loan status')
plt.xlabel('loan satts')
plt.ylabel("Average credit score")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("visualizations/question3_credit_by_status.png")
plt.show()

# Businesse that defaulted had the lowest average credit score. This means that lower credit scores are associated with greater risks of default

# ── 8. SAVE CLEAN DATA ────────────────────────────────────────
df.to_csv("clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to clean_data.csv")


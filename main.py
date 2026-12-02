import pandas as pd
import matplotlib.pyplot as plt
from datetime import date
from pathlib import Path

DATA_FILE = Path(__file__).with_name("expenses.csv")
COLUMNS = ["Date", "Type", "Category", "Description", "Amount"]


def load_data():
    if not DATA_FILE.exists():
        pd.DataFrame(columns=COLUMNS).to_csv(DATA_FILE, index=False)

    df = pd.read_csv(DATA_FILE)

    for column in COLUMNS:
        if column not in df.columns:
            df[column] = ""

    df = df[COLUMNS]
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0)
    return df


def save_data(df):
    df.to_csv(DATA_FILE, index=False)


def view_transactions(df):
    print("\n----- ALL TRANSACTIONS -----")
    if df.empty:
        print("No transactions found.")
    else:
        print(df.to_string(index=False))


def show_summary(df):
    total_income = df.loc[df["Type"] == "Income", "Amount"].sum()
    total_expenses = df.loc[df["Type"] == "Expense", "Amount"].sum()
    balance = total_income - total_expenses

    print("\n----- FINANCIAL SUMMARY -----")
    print(f"Total Income:      Rs. {total_income:,.2f}")
    print(f"Total Expenses:    Rs. {total_expenses:,.2f}")
    print(f"Remaining Balance: Rs. {balance:,.2f}")


def add_transaction(df):
    print("\n----- ADD TRANSACTION -----")
    transaction_type = input("Enter type (Income/Expense): ").strip().title()

    if transaction_type not in ["Income", "Expense"]:
        print("Please enter either Income or Expense.")
        return df

    category = input("Enter category: ").strip()
    description = input("Enter description: ").strip()

    try:
        amount = float(input("Enter amount: "))
        if amount <= 0:
            print("Amount must be greater than zero.")
            return df
    except ValueError:
        print("Please enter a valid number.")
        return df

    transaction_date = input(
        f"Enter date (YYYY-MM-DD) or press Enter for today [{date.today()}]: "
    ).strip()

    if transaction_date == "":
        transaction_date = str(date.today())

    try:
        pd.to_datetime(transaction_date, format="%Y-%m-%d")
    except ValueError:
        print("Invalid date. Please use YYYY-MM-DD.")
        return df

    new_row = pd.DataFrame([{
        "Date": transaction_date,
        "Type": transaction_type,
        "Category": category,
        "Description": description,
        "Amount": amount
    }])

    df = pd.concat([df, new_row], ignore_index=True)
    save_data(df)
    print("Transaction added successfully!")
    return df


def category_analysis(df):
    print("\n----- EXPENSE BY CATEGORY -----")
    expenses = df[df["Type"] == "Expense"]

    if expenses.empty:
        print("No expense records available.")
        return

    result = expenses.groupby("Category")["Amount"].sum()
    print(result.to_string())


def show_expense_chart(df):
    expenses = df[df["Type"] == "Expense"]

    if expenses.empty:
        print("No expense records available.")
        return

    category_totals = expenses.groupby("Category")["Amount"].sum()
    category_totals.plot(kind="bar", title="Expenses by Category")

    plt.xlabel("Category")
    plt.ylabel("Amount (Rs.)")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()


def monthly_analysis(df):
    print("\n----- MONTHLY EXPENSE ANALYSIS -----")

    if df.empty:
        print("No transactions available.")
        return

    valid_data = df.copy()
    valid_data["Date"] = pd.to_datetime(
        valid_data["Date"], errors="coerce"
    )
    valid_data = valid_data.dropna(subset=["Date"])

    if valid_data.empty:
        print("No valid date records available.")
        return

    valid_data["Month"] = valid_data["Date"].dt.strftime("%B %Y")

    result = valid_data.pivot_table(
        index="Month",
        columns="Type",
        values="Amount",
        aggfunc="sum",
        fill_value=0
    )

    for column in ["Income", "Expense"]:
        if column not in result.columns:
            result[column] = 0

    result["Balance"] = result["Income"] - result["Expense"]
    print(result[["Income", "Expense", "Balance"]].to_string())


def main():
    df = load_data()

    while True:
        print("\n========== PERSONAL EXPENSE TRACKER ==========")
        print("1. View all transactions")
        print("2. Add income or expense")
        print("3. Show financial summary")
        print("4. Category-wise expense analysis")
        print("5. Show expense chart")
        print("6. Monthly expense analysis")
        print("7. Exit")

        choice = input("Choose an option (1-7): ")

        if choice == "1":
            view_transactions(df)
        elif choice == "2":
            df = add_transaction(df)
        elif choice == "3":
            show_summary(df)
        elif choice == "4":
            category_analysis(df)
        elif choice == "5":
            show_expense_chart(df)
        elif choice == "6":
            monthly_analysis(df)
        elif choice == "7":
            print("Thank you for using Expense Tracker!")
            break
        else:
            print("Invalid choice. Please select 1-7.")


if __name__ == "__main__":
    main()

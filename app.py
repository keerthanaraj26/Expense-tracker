from flask import Flask, render_template, request, redirect, url_for
import csv
import os
from datetime import datetime

app = Flask(__name__)
FILE_NAME = "expenses.csv"

def ensure_csv_header():
    if not os.path.exists(FILE_NAME):
        # CSV does not exist → create with header
        with open(FILE_NAME, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Date", "Category", "Amount", "Description"])
    else:
        # CSV exists → check if first row is header
        with open(FILE_NAME, "r+", newline="", encoding="utf-8") as f:
            first_line = f.readline().strip()
            if first_line != "Date,Category,Amount,Description":
                # Prepend header
                rest = f.read()
                f.seek(0)
                f.write("Date,Category,Amount,Description\n" + first_line + "\n" + rest)

# Ensure CSV is ready before routes
ensure_csv_header()

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        category = request.form["category"]
        amount = request.form["amount"]
        description = request.form["description"]
        date = datetime.now().strftime("%Y-%m-%d")

        # Append expense to CSV
        with open(FILE_NAME, mode="a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow([date, category, amount, description])

        return redirect(url_for("index"))

    return render_template("index.html")


@app.route("/summary", methods=["GET", "POST"])
def summary():
    total = 0
    month = year = None

    if request.method == "POST":
        month = request.form["month"]
        year = request.form["year"]

        with open(FILE_NAME, mode="r", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            # Debug: print headers (optional)
            print("CSV HEADERS:", reader.fieldnames)

            for row in reader:
                # Skip rows if 'Date' column missing
                if "Date" not in row or "Amount" not in row:
                    continue

                date_value = row["Date"].strip()
                try:
                    y, m, _ = date_value.split("-")
                    if y == year and m == month:
                        total += float(row["Amount"])
                except ValueError:
                    continue  # skip invalid rows

    return render_template("summary.html", total=total, month=month, year=year)

if __name__ == "__main__":
    app.run(debug=True)

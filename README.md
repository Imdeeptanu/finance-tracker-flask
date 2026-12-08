# Finance Tracker

#### Video Demo: https://youtu.be/j5Ow_VtXccA

#### Description:

Finance Tracker is a full-stack personal finance web application built as the CS50x 2026 final project. The app helps users take control of their money by tracking income and expenses, visualizing spending patterns, and setting monthly budgets. It was built using Python, Flask, SQLite, Bootstrap 5, and Chart.js — all technologies covered throughout the CS50x course.

The idea behind this project came from a real need: most people struggle to keep track of where their money goes every month. By building a simple but powerful finance tracker, users can log every transaction, see exactly how much they are spending in each category, and set limits to avoid overspending. The app is designed to be clean, fast, and easy to use on any device.

## Features

### User Authentication
Users can register a new account with a username and password. Passwords are never stored in plain text — they are hashed using Werkzeug's `generate_password_hash` before being saved to the database. When logging in, `check_password_hash` is used to verify the password against the stored hash. Sessions are managed using Flask-Session with filesystem storage, so users stay logged in across page refreshes. Every route checks for an active session and redirects to the login page if the user is not authenticated.

### Dashboard
The dashboard is the home page of the app. It shows three summary cards at the top: Total Income, Total Expenses, and current Balance — all calculated live from the database for the logged-in user. Below the cards is a pie chart powered by Chart.js that breaks down expenses by category, giving users a visual overview of where their money is going. Next to the chart is a table showing the 5 most recent transactions so users can quickly see their latest activity.

### Add Transactions
Users can log any income or expense through the Add Transaction page. Each transaction requires a type (income or expense), an amount, a category selected from a dropdown, an optional description, and a date. The categories are pre-loaded into the database (Food, Rent, Transport, Shopping, Health, Education, Entertainment, Salary, Other) so users don't have to type them manually. Once submitted, the transaction is saved to the database and the user is redirected to the dashboard where the totals update immediately.

### Transaction History
The History page shows a complete table of all transactions for the logged-in user, sorted by date with the most recent first. Users can filter transactions by type (income or expense) or by category using the dropdowns at the top of the page, making it easy to find specific transactions. Each row in the table also has a Delete button that permanently removes that transaction from the database.

### Monthly Budgets
The Budget page lets users set a monthly spending limit for any category. For example, a user can set a ₹3,000 limit for Food in June 2026. The page then shows a progress bar for each budget, displaying how much of the limit has been spent so far that month. The progress bar turns yellow when spending reaches 75% of the limit and red when it exceeds 100%. An over-budget alert also appears below the bar showing exactly how much the user has gone over.

### Currency Formatting
All monetary values are displayed in Indian Rupee format (₹) with commas and two decimal places (e.g., ₹5,000.00) using a custom Jinja2 filter defined in app.py.

## Tech Stack

- **Backend:** Python 3, Flask, Flask-Session
- **Database:** SQLite3 (via Python's built-in sqlite3 module)
- **Frontend:** HTML5, CSS3, Bootstrap 5, Chart.js 4
- **Security:** Werkzeug password hashing
- **Environment:** CS50 Codespace (GitHub Codespaces)

## Files

- `app.py` — Main Flask application containing all routes and business logic including index, login, logout, register, add, history, delete, and budget
- `schema.sql` — SQLite database schema defining the users, categories, transactions, and budgets tables along with pre-loaded default categories
- `finance.db` — SQLite database file generated from schema.sql
- `templates/layout.html` — Base HTML template with Bootstrap navbar that all other templates extend using Jinja2 template inheritance
- `templates/login.html` — Login page with username and password form
- `templates/register.html` — Registration page with username, password, and confirmation fields
- `templates/index.html` — Dashboard page with summary cards, Chart.js pie chart, and recent transactions table
- `templates/add.html` — Add transaction form with type, amount, category, description, and date fields
- `templates/history.html` — Full transaction history with filter controls and delete buttons
- `templates/budget.html` — Budget management page with form to set limits and progress bars showing current spending
- `static/styles.css` — Custom CSS that adds rounded cards, shadows, and other visual polish on top of Bootstrap

## Design Decisions

One key design decision was to use Python's built-in `sqlite3` module instead of the CS50 `SQL` library. This makes the app more portable and avoids dependency on CS50-specific tools, while still keeping the code simple and readable.

Another decision was to pre-load categories into the database rather than letting users create custom ones. This keeps the UI simple and ensures the pie chart always has clean, consistent labels. In future versions, custom categories could be added.

The budget system was designed to work on a per-month basis using the `strftime('%Y-%m', date)` SQL function to match transactions to budgets by month. This allows users to set different limits for different months without previous months affecting current ones.

## How to Run

1. Clone or open the project in CS50 Codespace
2. Navigate to the project folder: `cd ~/finance_tracker`
3. Install dependencies: `pip install flask flask-session werkzeug`
4. Initialize the database: `python3 -c "import sqlite3; conn=sqlite3.connect('finance.db'); conn.executescript(open('schema.sql').read()); conn.commit()"`
5. Run the app: `flask run`
6. Open the browser at the URL shown in the terminal

## AI Assistance

CS50 Duck (cs50.ai) was used to help generate and debug portions of this code. All logic, structure, and design decisions were guided by the author.

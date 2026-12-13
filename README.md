# ExpenseAI – Smart Expense Tracker and Assistant

A web-based expense management application built using Python Flask, SQLite, HTML, CSS, and JavaScript.

ExpenseAI helps users record daily expenses using simple natural-language messages, automatically categorize expenses, and monitor their spending through an interactive dashboard.

## Features

- Add expenses using natural-language messages.
- Automatically extract expense amounts.
- Automatically categorize expenses.
- Store expense records in an SQLite database.
- View total expenses and transaction count.
- View category-wise expense breakdown.
- View recent expense history.
- Delete expense records.
- Flask REST API for expense management.
- Responsive dashboard interface.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Database | SQLite |
| API | Flask REST API |
| Code Editor | Visual Studio Code |

## Project Structure

```text
ExpenseAI/
│
├── app.py
├── requirements.txt
├── expenses.db
│
├── templates/
│   └── index.html
│
├── static/
│   ├── style.css
│   └── script.js
│
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/ExpenseAI.git
```

### 2. Open the Project Folder

```bash
cd ExpenseAI
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

For Windows:

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 6. Run the Application

```bash
python app.py
```

### 7. Open in Browser

```text
http://127.0.0.1:5000
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/expenses` | Retrieve expense records and dashboard statistics |
| POST | `/api/expenses` | Add a new expense |
| DELETE | `/api/expenses/<id>` | Delete an expense by ID |

## Database

ExpenseAI uses SQLite to store expense information.

The database contains expense details such as:

- Expense ID
- Description
- Amount
- Category
- Date and time

## Future Enhancements

- Monthly and yearly expense reports.
- Expense charts and visual analytics.
- Budget planning and alerts.
- User authentication.
- AI-powered spending insights.
- Export expense reports to PDF and Excel.

## Author

Developed as a Python Flask web application project.

## License

This project is available for educational and personal portfolio purposes.

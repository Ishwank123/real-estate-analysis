# Real Estate Analysis Backend (Django + DRF)

This project is a backend service designed for the **Sigmavalue Full Stack Developer Assignment**. It processes a real estate Excel dataset and returns locality‑based insights through a simple API endpoint.

---

## 🚀 Features

* Load and parse Excel data (`.xlsx`)
* Filter records by locality (e.g., "Analyze Wakad")
* Auto-detect price and demand columns using smart heuristics
* Generate structured JSON output:

  * **summary** (mock LLM text)
  * **chart data** (year, price, demand)
  * **filtered table** (records for that locality)
* Debug mode: return dataset column names
* Supports optional Excel path in request

---

## 📂 Project Structure

```
realestate-backend/
│ manage.py
│ real_estate.xlsx
│ requirements.txt
├ backend/
└ estateapi/
    ├ views.py
    ├ urls.py
    ├ excel_processor.py
    ├ utils.py
    ├ serializers.py
    ├ models.py
    └ apps.py
```

---

## ⚙️ Setup Instructions

### 1. Create Virtual Environment

```
python -m venv venv
```

Activate it:

```
venv\Scripts\activate   # Windows
source venv/bin/activate # macOS/Linux
```

### 2. Install Requirements

```
pip install -r requirements.txt
```

### 3. Place Your Excel File

Download your Google Sheet as `.xlsx` and rename it:

```
real_estate.xlsx
```

Place it in the SAME folder as `manage.py`.

### 4. Run Migrations

```
python manage.py migrate
```

### 5. Start Server

```
python manage.py runserver
```

---

## 🧪 Testing the API

Use **Postman**, **Thunder Client**, or **PowerShell**.

### Endpoint

```
POST http://127.0.0.1:8000/api/query/
```

### Example Body

```
{
  "query": "Analyze Wakad"
}
```

### Example PowerShell Test

```
Invoke-RestMethod -Uri http://127.0.0.1:8000/api/query/ -Method Post -Body (ConvertTo-Json @{ query = "Analyze Wakad" }) -ContentType "application/json"
```

---

## 🛠 Debugging

To list column names from the Excel file:

```
{
  "query": "__columns__"
}
```

---

## 📦 API Response Format

```
{
  "summary": "...",
  "chart": {
    "year": [...],
    "price": [...],
    "demand": [...]
  },
  "table": [ ... ]
}
```

---

## 📘 Notes

* No database models are required.
* Summary text is mocked but can be replaced with LLM.
* Auto-detection makes the backend tolerant to different column names.

---

## 📄 Assignment Reference

The assignment PDF used for this implementation was uploaded locally: `/mnt/data/Sigmavalue Full Stack Developer Assignment 2025.pdf`.

---

## 🤝 Contributing

Feel free to modify, extend, or improve the logic. This backend can integrate easily with a React frontend for the full chatbot interface.

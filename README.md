# 🛒 E-commerce Customer Segmentation System

Welcome to the **Customer Segmentation System**! This end-to-end data analytics application uses **Machine Learning (K-Means Clustering)** to automatically segment e-commerce customers based on their purchasing behavior. It features a complete **Django** web interface for visualizing customer segments, monitoring churn risk, and generating actionable marketing insights.

Stop guessing who your best customers are. Let the data decide! 🚀

---

## 📂 Project Structure

The project follows a modular Django architecture, separating the core application logic from the Machine Learning pipeline.

```bash
ecommerce_segmentation/
├── config/                 # Django project settings
│   ├── settings.py
│   ├── urls.py
│   ├── celery.py           # Background task configuration
│   └── wsgi.py
├── segmentation/           # Main Django App
│   ├── models.py           # DB Schemas (Customer, Transaction)
│   ├── views.py            # Web logic & Dashboard endpoints
│   ├── tasks.py            # Async tasks for ML training
│   ├── management/
│   │   └── commands/
│   │       └── load_data.py # Custom script to ingest CSV data
│   └── templates/          # HTML Frontend (Dashboard, Details)
├── ml_models/              # Machine Learning Logic
│   ├── rfm.py              # RFM Feature Engineering
│   └── pipelines.py        # K-Means Clustering Pipeline
├── data/
│   └── raw/                # Store your input CSV files here
├── requirements.txt
├── Dockerfile
└── docker-compose.yml
```

---

## ⚙️ Setup and Installation

Follow these steps to deploy the application locally.

### 1. Prerequisites

Ensure you have the following installed:

* **Python 3.9+**
* **Git** (optional, for cloning)
* **Redis** (Optional, only if running async tasks with Celery)

### 2. Environment Setup

**Clone or Create the Project Directory:**
```bash
mkdir ecommerce_segmentation
cd ecommerce_segmentation
```

**Create and Activate Virtual Environment:**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

**Install Dependencies:**
```bash
pip install -r requirements.txt
```

### 3. Database Initialization

We use SQLite by default for local development.

**Run Migrations:**
```bash
python manage.py makemigrations segmentation
python manage.py migrate
```

**Create Admin User:**
```bash
python manage.py createsuperuser
# Follow prompts to set username and password
```

### 4. Data Ingestion

The system requires transaction data to function.

**Download Data:** Get the [Online Retail Dataset (CSV)](https://www.kaggle.com/datasets/tunguz/online-retail) and place it in `data/raw/online_retail.csv`.

**Run Ingestion Command:**
```bash
python manage.py load_data data/raw/online_retail.csv
```

*Note: This may take 1-2 minutes depending on file size.*

### 5. Launch Application

**Start the Server:**
```bash
python manage.py runserver
```

**Access the Dashboard:**
Open your browser and go to `http://127.0.0.1:8000/`.

---

## 🧩 How It Works (Usage)

This system transforms raw sales data into strategic business intelligence using a 3-step pipeline.

**Ingestion:** The system loads raw transaction data including InvoiceNo, StockCode, Quantity, Price, and CustomerID.

**RFM Processing:** It calculates three key metrics for every customer: Recency (days since last purchase), Frequency (total number of purchases), and Monetary (total money spent).

**Clustering & Visualization:** Click the "Retrain Model" button on the dashboard. The K-Means algorithm groups customers into 4 distinct segments. View the results in an interactive 3D Scatter Plot.

---

## 📊 Customer Segments Explained

The model automatically assigns one of the following labels to each customer:

| Segment Name | Characteristics | Marketing Strategy |
| --- | --- | --- |
| 🏆 **Champions** | High Spend, Frequent, Recent | **Reward:** VIP access, early product launches. |
| 💎 **Loyal Customers** | Steady Spend, Reliable Frequency | **Upsell:** Recommend complementary products. |
| ⚠️ **At Risk** | High Spend history, but inactive recently | **Win-Back:** Send aggressive discount emails. |
| 💤 **Hibernating** | Low Spend, Low Frequency, Inactive | **Ignore:** Don't waste ad budget here. |

---

## 🐳 Docker Deployment (Optional)

To run the full stack including PostgreSQL and Redis using Docker:

**Build and Run:**
```bash
docker-compose up --build
```

**Access:** The app will be available at `http://localhost:8000`.

---

## 🛠 Adding New Data Sources

To use your own retail dataset from sources like Shopify or Amazon, open `segmentation/management/commands/load_data.py`, locate the `handle()` function, and map your CSV column names to the Django Model fields:

```python
Transaction(
    customer=cust,
    invoice_no=row['YOUR_ORDER_ID_COLUMN'],
    invoice_date=pd.to_datetime(row['YOUR_DATE_COLUMN']),
    unit_price=row['YOUR_PRICE_COLUMN'],
    # ...
)
```

---

## 🛑 Shutting Down

To stop the server, press **Ctrl+C** in the terminal where `runserver` is running.

If using Docker:
```bash
docker-compose down
```

# 🛒 Flipkart Product Analytics & Business Intelligence Dashboard

An end-to-end data analytics and business intelligence project built with **Python (pandas)**, **MySQL**, **Streamlit**, and **Power BI**. The pipeline cleans, transforms, and consolidates Flipkart product catalog, pricing, rating, and seller datasets into a relational MySQL database (`flipkart_analytics`) powering both an interactive Streamlit web application and a 4-page Power BI dashboard.

---

## 📌 Project Architecture & Pipeline

1. **Data Cleaning, Preprocessing & Feature Engineering (`notebooks/`)**
   - Cleans and standardizes three datasets: `flipkart_other_products`, `category_catalog`, and `seller_performance`.
   - Checks missing values, whitespace, duplicate `product_id` values, and statistical outliers (`1.5 * IQR`).
   - Engineers derived features (`discount_price`, `discount_amount`, `price_difference`, and `rating_category`).
   - Loads cleaned tables into MySQL (`flipkart_analytics`) via **SQLAlchemy** and **PyMySQL**.

2. **Relational Database & SQL Layer (`sql/`)**
   - **Database:** `flipkart_analytics`
   - **Base Tables:** `flipkart_other_products`, `category_catalog`, `seller_performance`
   - **SQL Views (2):** `all_products`, `seller_summary`

3. **Interactive Web Application (`app.py`)**
   - **Dashboard:** KPI summary cards, horizontal filter bar (`Category`, `Brand`, `Seller`), and 2x2 Plotly visualizations across *Product & Category*, *Pricing & Discount*, *Ratings & Reviews*, and *Seller Performance*.
   - **Data Explorer:** Multi-attribute filtering, keyword search, interactive table preview, and CSV export.
   - **CRUD Operations:** Create, Read, Update, and Delete workflows with parameterized SQL queries, derived-field updates, and cache invalidation.
   - **SQL Query Explorer:** 15 pre-built business queries covering aggregations, `GROUP BY` / `HAVING`, subqueries, `UNION ALL`, and `JOIN` operations with CSV download.

4. **Business Intelligence Reporting (`powerbi/Flipkart Dashboard.pbix`)**
   - 4-page interactive Power BI report featuring custom Flipkart theme styling, dynamic slicers, KPI cards, category/sub-category matrices, Top N brand rankings, pricing/discount distributions, rating correlations, and seller stock performance.

---

## 🛠️ Required Libraries & Tools

- **Python 3.10+**
- **Libraries:** `pandas`, `numpy`, `matplotlib`, `seaborn`, `plotly`, `streamlit`, `streamlit-option-menu`, `sqlalchemy`, `pymysql`, `cryptography`
- **Database:** MySQL Server 8.0+
- **BI Tool:** Microsoft Power BI Desktop

---

## ⚙️ Project Setup & Database Configuration

### 1. Clone the Repository
```bash
git clone [https://github.com/Abinisha96/flipkart-product-analytics.git](https://github.com/Abinisha96/flipkart-product-analytics.git)
cd flipkart-product-analytics
```

### 2. Install Python Dependencies
Install the required packages using your Python / Anaconda environment:
```bash
python -m pip install -r requirements.txt
```
*(Or run directly with your Anaconda Python interpreter on Windows:)*
```powershell
& "C:\Users\Abinisha\anaconda3\python.exe" -m pip install -r requirements.txt
```

### 3. Set Up MySQL & Streamlit Secrets
1. Ensure **MySQL Server 8.0+** is running and create the `flipkart_analytics` database.
2. Run the Jupyter notebooks and SQL queries to load the cleaned tables (`flipkart_other_products`, `category_catalog`, `seller_performance`) and create the SQL views (`all_products`, `seller_summary`).
3. Create `.streamlit/secrets.toml` (already listed in `.gitignore` so local credentials stay out of Git) with your database settings:
```toml
[mysql]
host = "localhost"
port = 3306
user = "root"
password = "your_mysql_password"
database = "flipkart_analytics"
```

### 4. Run the Streamlit App & Open Power BI
- **Start the Streamlit Web App:**
```bash
streamlit run app.py
```
*(Or on Windows with Anaconda:)*
```powershell
& "C:\Users\Abinisha\anaconda3\python.exe" -m streamlit run app.py
```
- **Open the Power BI Dashboard:** Open `Flipkart Dashboard` (`.pbix`) in **Microsoft Power BI Desktop** and refresh the connection to `flipkart_analytics` if needed.

---

## 📂 Project Structure

```text
flipkart-product-analytics/
├── .streamlit/
│   ├── config.toml
│   └── secrets.toml          # Local only (ignored by Git)
├── .gitignore
├── app.py                    # Streamlit web application
├── category_catalog_cleaned.ipynb
├── CSV data cleaning.ipynb
├── seller_performance_cleaned.ipynb
├── mysql_queries.sql         # SQL views & analytical queries
├── Flipkart Dashboard.pbix   # Power BI report
├── requirements.txt
└── README.md
```

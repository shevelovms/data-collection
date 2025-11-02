# 📊 Data Collection Master Project

### *Showcasing multi-source data collection and transformation pipelines using SQL, Python, APIs, and web scraping.*

> **Disclaimer:**  
> This project was created for educational and portfolio purposes.  
> All data is either synthetic, publicly available, or web-scraped from open practice datasets (e.g., *Books to Scrape*).  
> No confidential or proprietary information is included.

---

## 🧠 Objective
To demonstrate the ability to gather, clean, and visualize data from diverse sources — databases, CSV files, public APIs, and web pages — and to build reproducible data workflows across multiple formats.

This master project consolidates four mini-projects, each exploring a different data acquisition method. Together, they form a complete picture of real-world data collection and preparation skills.

---

## 🧩 Project Components

| # | Project | Source Type | Tools | Description |
|---|----------|-------------|--------|--------------|
| 1 | **Chinook SQL Analysis** | SQL Database | SQLite, Python | Queried and analyzed a digital music store database to explore sales patterns, customer behavior, and revenue by genre. |
| 2 | **Logistics Data Cleaning** | CSV Files | Python (Pandas) | Cleaned, standardized, and aggregated shipment and cost data to create a consistent dataset for analysis. |
| 3 | **OpenWeather API Project** | Public API | Python (Requests, JSON) | Collected real-time weather data from the OpenWeatherMap API and analyzed patterns in temperature and conditions. |
| 4 | **Books to Scrape Web Scraping** | Website | Python (BeautifulSoup, Requests), Looker Studio | Scraped 1,000+ book listings from *BooksToScrape.com*, cleaned and structured the data, and visualized insights in Looker Studio. |

---

## ⚙️ Tech Stack
**Languages:** Python, SQL  
**Libraries:** Pandas, Requests, BeautifulSoup, Matplotlib  
**Data Sources:** SQL database, CSV files, APIs, HTML pages  
**Visualization:** Matplotlib, Looker Studio  
**Environment:** Jupyter Notebook, GitHub  

---

## 📈 Highlights
- Designed reusable data ingestion and transformation workflows for four different data source types  
- Implemented structured data cleaning and schema alignment using Python and SQL  
- Built both static (Matplotlib) and interactive (Looker Studio) visualizations  
- Demonstrated full-cycle data pipeline skills applicable to analytics and reporting roles  

---

## 🔗 Live Visualization
View the interactive dashboard here:  
👉 [Books to Scrape — Data Collection Dashboard](https://lookerstudio.google.com/reporting/5d380317-eb27-4bb2-8645-c710576f590b/page/mjZcF)

---

## 🗂️ Repository Structure
```
data-collection/
│
├── 01_chinook_sql/
│ └── Chinook_Analysis.ipynb
│
├── 02_logistics_csv/
│ └── Logistics_Data_Cleaning.ipynb
│
├── 03_openweather_api/
│ └── Weather_Data_Collection.ipynb
│
├── 04_books_webscraping/
│ ├── data/
│ │ ├── processed/
│ │ └── raw/
│ │ ├── homepage.html
│ │ ├── categories/
│ │ └── details/
│ │ └── index.html
│ │
│ ├── src/
│ │ ├── config.py
│ │ ├── fetch.py
│ │ ├── parse.py
│ │ ├── pipeline.py
│ │ └── utils.py
│ │
│ ├── requirements.txt
│ └── looker_dashboard_link.txt
│
├── presentation/
│ └── Data_Collection_Master_Presentation.pptx
│
└── README.md
```

---

## 🪄 About Me
**Nick Shevelov** — logistics specialist turned data analyst.  
Building projects in **Excel, Python, and SQL** to uncover insights and drive operational improvement.  

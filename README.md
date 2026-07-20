# 🏙️ Smart City Visualization Dashboard
### Final Year Data Analytics Project
**Stack:** Python Flask · MySQL · HTML/CSS · Chart.js · Power BI Embedded

---

## 📁 Project Structure

```
smart_city_dashboard/
│
├── app.py                        ← Main Flask application
├── requirements.txt              ← Python dependencies
├── setup_database.sql            ← MySQL setup script
│
├── templates/                    ← HTML pages (Jinja2)
│   ├── base.html                 ← Shared layout (sidebar + topbar)
│   ├── login.html                ← Login page
│   ├── register.html             ← Registration page
│   ├── dashboard.html            ← Overview dashboard
│   ├── comparison.html           ← City comparison page
│   └── analytics.html            ← Detailed analytics tabs
│
├── static/
│   └── css/
│       └── style.css             ← All styling
│
└── datasets/                     ← Your CSV files
    ├── india_pollution_dataset_2000.csv
    ├── india_air_quality_weather_dataset_2000.csv
    ├── accident_prediction_india_2000.csv
    ├── india_water_resources_dataset_2000.csv
    └── indian_roads_dataset_2000.csv
```

---

## ⚙️ Step-by-Step Setup in VS Code

### Step 1 — Install Prerequisites
Make sure these are installed on your computer:
- Python 3.10+ → https://python.org
- MySQL Community Server → https://dev.mysql.com/downloads/
- VS Code → https://code.visualstudio.com

Install the VS Code extension: **Python** (by Microsoft)

---

### Step 2 — Open the Project in VS Code
```
File → Open Folder → select smart_city_dashboard/
```

---

### Step 3 — Create a Virtual Environment
Open the VS Code Terminal (`Ctrl + ~`) and run:

```bash
# Create virtual environment
python -m venv venv

# Activate it (Windows)
venv\Scripts\activate

# Activate it (Mac/Linux)
source venv/bin/activate
```

You should see `(venv)` appear in your terminal prompt.

---

### Step 4 — Install Python Dependencies
```bash
pip install -r requirements.txt
```

---

### Step 5 — Set Up MySQL Database

**Option A — Using MySQL Workbench:**
1. Open MySQL Workbench
2. Connect to your local MySQL server
3. Open `setup_database.sql` from this project
4. Click the ⚡ lightning bolt button to run all queries

**Option B — Using MySQL terminal:**
```bash
mysql -u root -p
```
Then paste the contents of `setup_database.sql` and press Enter.

---

### Step 6 — Update Database Password in app.py
Open `app.py` and find this section near the top:

```python
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "your_mysql_password",   # ← Change this!
    "database": "smart_city_db"
}
```

Replace `"your_mysql_password"` with your actual MySQL root password.

---

### Step 7 — Run the Application
```bash
python app.py
```

You should see:
```
✅ Database initialized successfully.
 * Running on http://127.0.0.1:5000
```

---

### Step 8 — Open in Browser
Go to: **http://127.0.0.1:5000**

Login with:
- **Username:** admin
- **Password:** admin123

---

## 📊 How to Embed Power BI Dashboards

### Step A — Prepare Your Data in Power BI Desktop
1. Download **Power BI Desktop** free from: https://powerbi.microsoft.com
2. Open Power BI Desktop
3. Click **Home → Get Data → Text/CSV**
4. Load your CSV files from the `datasets/` folder
5. Build your visualizations (bar charts, maps, line charts, etc.)

### Step B — Publish to Power BI Service
1. Sign in with a Microsoft/school account (free)
2. In Power BI Desktop → **Home → Publish**
3. Choose a workspace and click **Publish**

### Step C — Get the Embed URL
1. Go to https://app.powerbi.com
2. Open your published report
3. Click **File → Embed report → Website or portal**
4. Copy the `src="..."` URL from the iframe code shown

### Step D — Paste Into app.py
Open `app.py` and replace the placeholder URLs:

```python
POWERBI_URLS = {
    "pollution":   "https://app.powerbi.com/reportEmbed?reportId=abc123...",
    "accidents":   "https://app.powerbi.com/reportEmbed?reportId=def456...",
    "air_quality": "https://app.powerbi.com/reportEmbed?reportId=ghi789...",
    "water":       "https://app.powerbi.com/reportEmbed?reportId=jkl012...",
    "overview":    "https://app.powerbi.com/reportEmbed?reportId=mno345...",
}
```

Restart Flask (`Ctrl+C` then `python app.py`) and the dashboards will appear!

---

## 🗺️ Page Guide

| URL | Page |
|-----|------|
| `/login` | Login page |
| `/register` | Create new account |
| `/dashboard` | Overview with stat cards + charts |
| `/comparison` | City-by-city AQI & accident comparison |
| `/analytics` | Tabbed analytics with Power BI embeds |
| `/logout` | Clear session and return to login |

---

## 🧪 Technologies Used

| Technology | Purpose |
|-----------|---------|
| Python Flask | Web server & routing |
| MySQL | User authentication database |
| Jinja2 (Flask) | HTML templating |
| Chart.js | Interactive charts from CSV data |
| Power BI | Embedded analytics dashboards |
| Pandas | Reading & aggregating CSV files |
| CSS Variables | Consistent theming |

---

## ⚠️ Common Errors & Fixes

**"Access denied for user root"**
→ Wrong MySQL password in `DB_CONFIG`. Double-check and update.

**"ModuleNotFoundError: No module named 'flask'"**
→ Virtual environment not activated. Run `venv\Scripts\activate` first.

**"No such file or directory: datasets/..."**
→ Make sure CSV files are in the `datasets/` folder inside the project.

**Power BI shows a blank iframe**
→ Your embed URL may require you to be signed into Power BI. Use "Publish to web" for fully public embeds, or the organization embed for authenticated reports.

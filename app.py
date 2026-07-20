from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from functools import wraps
import mysql.connector
import pandas as pd
import os, json

app = Flask(__name__)
app.secret_key = "smartcity2024"

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Jerli@2003SQL",
    "database": "smart_city_db",
    "auth_plugin": "mysql_native_password"
}

BASE_DIR      = os.path.dirname(os.path.abspath(__file__))
DATASETS      = os.path.join(BASE_DIR, "datasets")
POLLUTION_CSV = os.path.join(DATASETS, "india_pollution_dataset_2000.csv")
ACCIDENT_CSV  = os.path.join(DATASETS, "accident_prediction_india_2000.csv")
WATER_CSV     = os.path.join(DATASETS, "india_water_resources_dataset_2000.csv")
AIR_CSV       = os.path.join(DATASETS, "india_air_quality_weather_dataset_2000.csv")
ROADS_CSV     = os.path.join(DATASETS, "indian_roads_dataset_2000.csv")

LOOKER_STUDIO_URLS = {
    "overview":    "https://datastudio.google.com/embed/reporting/a79e8ddc-ef58-48af-92fd-7ae40750b782/page/esMwF",
    "comparison":  "https://datastudio.google.com/embed/reporting/a79e8ddc-ef58-48af-92fd-7ae40750b782/page/p_stt7hwv42d",
    "pollution":   "https://datastudio.google.com/embed/reporting/a79e8ddc-ef58-48af-92fd-7ae40750b782/page/p_dplz3gw42d",
    "air_quality": "https://datastudio.google.com/embed/reporting/a79e8ddc-ef58-48af-92fd-7ae40750b782/page/p_rig9fr322d",
    "accidents":   "https://datastudio.google.com/embed/reporting/a79e8ddc-ef58-48af-92fd-7ae40750b782/page/p_heolsnv32d",
    "water":       "https://datastudio.google.com/embed/reporting/a79e8ddc-ef58-48af-92fd-7ae40750b782/page/p_sah0o5v32d",
    "roads":       "https://datastudio.google.com/embed/reporting/a79e8ddc-ef58-48af-92fd-7ae40750b782/page/p_c8cfbow32d",
}
# ─────────────────────────────────────────
# Database
# ─────────────────────────────────────────
def get_db():
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except Exception as e:
        print("DB Error:", e)
        return None

# ─────────────────────────────────────────
# Login Required
# ─────────────────────────────────────────
def login_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrap

# ─────────────────────────────────────────
# Data Helpers
# ─────────────────────────────────────────
def get_city_data():
    try:
        df   = pd.read_csv(POLLUTION_CSV)
        poll = df.groupby("city")["avg_aqi"].mean().round(1).reset_index()
        poll.columns = ["city", "aqi"]
        df2  = pd.read_csv(ACCIDENT_CSV)
        col  = "City Name" if "City Name" in df2.columns else "city"
        acc  = df2.groupby(col).size().reset_index(name="accidents")
        acc.columns = ["city", "accidents"]
        top  = pd.merge(poll, acc, on="city", how="outer").fillna(0).nlargest(8, "aqi")
        return {
            "cities":    top["city"].tolist(),
            "aqi":       top["aqi"].tolist(),
            "accidents": [int(v) for v in top["accidents"].tolist()]
        }
    except Exception as e:
        print("City data error:", e)
        return {
            "cities":    ["Delhi","Mumbai","Kolkata","Chennai","Bangalore","Hyderabad","Pune","Jaipur"],
            "aqi":       [145, 98, 110, 65, 72, 80, 75, 130],
            "accidents": [320, 210, 290, 150, 180, 170, 140, 200]
        }

def get_stats():
    try:
        df1  = pd.read_csv(POLLUTION_CSV)
        df2  = pd.read_csv(ACCIDENT_CSV)
        df3  = pd.read_csv(WATER_CSV)
        safe = round((df3["water_quality_status"] == "Safe").mean() * 100, 1) if "water_quality_status" in df3.columns else 0
        return {
            "avg_aqi":      round(df1["avg_aqi"].mean(), 1),
            "total_acc":    len(df2),
            "cities_count": df1["city"].nunique(),
            "safe_water":   safe
        }
    except Exception as e:
        print("Stats error:", e)
        return {"avg_aqi": 94.2, "total_acc": 2000, "cities_count": 12, "safe_water": 68.5}

# ─────────────────────────────────────────
# Main Routes
# ─────────────────────────────────────────
@app.route("/")
def home():
    return redirect(url_for("dashboard") if "user" in session else url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        u = request.form.get("username", "").strip()
        p = request.form.get("password", "").strip()
        conn = get_db()
        if conn:
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM users WHERE username=%s AND password=%s", (u, p))
            user = cur.fetchone()
            cur.close(); conn.close()
            if user:
                session["user"] = user["username"]
                return redirect(url_for("dashboard"))
            error = "Wrong username or password!"
        else:
            error = "Database connection failed!"
    return render_template("login.html", error=error)

@app.route("/register", methods=["GET", "POST"])
def register():
    message = None
    if request.method == "POST":
        u = request.form.get("username", "").strip()
        p = request.form.get("password", "").strip()
        e = request.form.get("email", "").strip()
        conn = get_db()
        if conn:
            cur = conn.cursor()
            try:
                cur.execute("INSERT INTO users (username,password,email) VALUES (%s,%s,%s)", (u, p, e))
                conn.commit()
                message = {"type": "success", "text": "Account created! Please login."}
            except:
                message = {"type": "error", "text": "Username already exists!"}
            cur.close(); conn.close()
    return render_template("register.html", message=message)

@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html",
        user=session["user"],
        stats=get_stats(),
        looker_url=LOOKER_STUDIO_URLS["overview"]
    )

@app.route("/comparison")
@login_required
def comparison():
    return render_template("comparison.html",
        user=session["user"],
        chart_data=json.dumps(get_city_data()),
        looker_url=LOOKER_STUDIO_URLS["comparison"]  # ← change this
    )

@app.route("/analytics")
@login_required
def analytics():
    return render_template("analytics.html",
        user=session["user"],
        looker_urls=LOOKER_STUDIO_URLS
    )

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ─────────────────────────────────────────
# Dataset Routes
# ─────────────────────────────────────────
@app.route("/air-quality")
@login_required
def air_quality():
    try:
        df    = pd.read_csv(AIR_CSV)
        stats = {
            "avg_aqi":  round(float(df["avg_aqi"].mean()), 1),
            "avg_pm25": round(float(df["pm2_5"].mean()), 1),
            "cities":   int(df["city"].nunique()),
            "records":  int(len(df))
        }
        top   = df.groupby("city")["avg_aqi"].mean().round(1).nlargest(10).reset_index()
        chart = {
            "cities": top["city"].tolist(),
            "aqi":    [round(float(v), 1) for v in top["avg_aqi"].tolist()]
        }
        rows  = json.loads(df.head(20).to_json(orient="records"))
    except Exception as e:
        print("Air quality error:", e)
        stats = {"avg_aqi": 0, "avg_pm25": 0, "cities": 0, "records": 0}
        chart = {"cities": [], "aqi": []}
        rows  = []
    return render_template("air_quality.html",
        user=session["user"], stats=stats, chart=chart, rows=rows,
        looker_url=LOOKER_STUDIO_URLS["air_quality"])


@app.route("/road-accidents")
@login_required
def road_accidents():
    try:
        df  = pd.read_csv(ACCIDENT_CSV)
        sev = df["Accident Severity"].value_counts()
        stats = {
            "total":            int(len(df)),
            "avg_casualties":   round(float(df["Number of Casualties"].mean()), 1),
            "total_fatalities": int(df["Number of Fatalities"].sum()),
            "states": int(df["State Name"].nunique().item()) if hasattr(df["State Name"].nunique(), 'item') else int(df["State Name"].nunique())
        }
        chart = {
            "labels": sev.index.tolist(),
            "values": [int(v) for v in sev.values.tolist()]
        }
        rows  = json.loads(df.head(20).to_json(orient="records"))
        stats = json.loads(json.dumps(stats))
        chart = json.loads(json.dumps(chart))
    except Exception as e:
        print("Accidents error:", e)
        import traceback; traceback.print_exc()
        stats = {"total": 0, "avg_casualties": 0, "total_fatalities": 0, "states": 0}
        chart = {"labels": [], "values": []}
        rows  = []
    return render_template("road_accidents.html",
        user=session["user"], stats=stats, chart=chart, rows=rows,
        looker_url=LOOKER_STUDIO_URLS["accidents"])
df = pd.read_csv(ACCIDENT_CSV)
# Clean the column
df["Accident Severity"] = df["Accident Severity"].str.strip().str.title()


@app.route("/water-resources")
@login_required
def water_resources():
    try:
        df = pd.read_csv(WATER_CSV)
        vc = df["water_quality_status"].value_counts()
        stats = {
            "safe_pct": round(float((df["water_quality_status"] == "Safe").mean() * 100), 1),
            "avg_ph":   round(float(df["ph_level"].mean()), 2),
            "avg_tds":  round(float(df["tds_mg_per_l"].mean()), 1),
            "records":  int(len(df))
        }
        chart = {
            "labels": vc.index.tolist(),
            "values": [int(v) for v in vc.values.tolist()]
        }
        rows  = json.loads(df.head(20).to_json(orient="records"))
    except Exception as e:
        print("Water error:", e)
        stats = {"safe_pct": 0, "avg_ph": 0, "avg_tds": 0, "records": 0}
        chart = {"labels": [], "values": []}
        rows  = []
    return render_template("water_resources.html",
        user=session["user"], stats=stats, chart=chart, rows=rows,
        looker_url=LOOKER_STUDIO_URLS["water"])


@app.route("/pollution")
@login_required
def pollution():
    try:
        df    = pd.read_csv(POLLUTION_CSV)
        stats = {
            "avg_aqi":  round(float(df["avg_aqi"].mean()), 1),
            "avg_pm25": round(float(df["pm2_5"].mean()), 1),
            "cities":   int(df["city"].nunique()),
            "records":  int(len(df))
        }
        top   = df.groupby("city")["pm2_5"].mean().round(1).nlargest(10).reset_index()
        chart = {
            "cities": top["city"].tolist(),
            "pm25":   [round(float(v), 1) for v in top["pm2_5"].tolist()]
        }
        rows  = json.loads(df.head(20).to_json(orient="records"))
    except Exception as e:
        print("Pollution error:", e)
        stats = {"avg_aqi": 0, "avg_pm25": 0, "cities": 0, "records": 0}
        chart = {"cities": [], "pm25": []}
        rows  = []
    return render_template("pollution.html",
        user=session["user"], stats=stats, chart=chart, rows=rows,
        looker_url=LOOKER_STUDIO_URLS["air_quality"])

@app.route("/roads")
@login_required
def roads():
    try:
        df = pd.read_csv(ROADS_CSV)
        sev  = df["accident_severity"].value_counts()
        road = df["road_type"].value_counts()
        city_risk = df.groupby("city")["risk_score"].mean().round(1).nlargest(10).reset_index()
        stats = {
            "records":     int(len(df)),
            "avg_risk":    round(float(df["risk_score"].mean()), 1),
            "avg_traffic": str(df["traffic_density"].value_counts().index[0]),
            "cities":      int(df["city"].nunique())
        }
        chart = {
            "road_labels": road.index.tolist(),
            "road_values": [int(v) for v in road.values.tolist()],
            "sev_labels":  sev.index.tolist(),
            "sev_values":  [int(v) for v in sev.values.tolist()],
            "city_labels": city_risk["city"].tolist(),
            "city_values": [round(float(v),1) for v in city_risk["risk_score"].tolist()]
        }
        rows = json.loads(df.head(20).to_json(orient="records"))
        stats = json.loads(json.dumps(stats))
        chart = json.loads(json.dumps(chart))
    except Exception as e:
        print("Roads error:", e)
        import traceback; traceback.print_exc()
        stats = {"records":0,"avg_risk":0,"avg_traffic":0,"cities":0}
        chart = {"road_labels":[],"road_values":[],"sev_labels":[],"sev_values":[],"city_labels":[],"city_values":[]}
        rows = []
    return render_template("roads.html",
        user=session["user"], stats=stats, chart=chart, rows=rows,
        looker_url=LOOKER_STUDIO_URLS["roads"])

# ─────────────────────────────────────────
# Start
# ─────────────────────────────────────────
if __name__ == "__main__":
    conn = get_db()
    if conn:
        cur = conn.cursor()
        cur.execute("""CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(100) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL,
            email VARCHAR(150),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
        try:
            cur.execute("INSERT IGNORE INTO users (username,password,email) VALUES ('admin','admin123','admin@smartcity.in')")
            conn.commit()
        except:
            pass
        cur.close(); conn.close()
        print("Database ready!")
    else:
        print("Check MySQL password in DB_CONFIG")
    print("Starting Smart City Dashboard...")
    app.run(host="127.0.0.1", port=5000, debug=True)

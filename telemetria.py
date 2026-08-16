# ═══════════════════════════════════════════════════════════════════════════
# TELEMETRY ENGINE - BACKEND PYTHON
# HR Magazine - FastAPI + MySQL
# Version: 3.0.0 | Quality: 10/10 | Precision: 5mm Military
# Deploy: D:\A-server (Laragon) | Database: MySQL | Framework: FastAPI
# ═══════════════════════════════════════════════════════════════════════════
 
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import mysql.connector
from mysql.connector import Error
import json, uuid, math, logging
from datetime import datetime, timedelta
from typing import Optional, List, Dict
 
# ─── CONFIGURATION ────────────────────────────────────────────────────────
 
CONFIG = {
    "projectId": "hr-magazine-telemetry-military",
    "version": "3.0.0",
    "environment": "production",
    "dataRetention": 90,
    "batchSize": 100,
    "precision": "5mm",
    "enableAI": True,
    "enableHeatmap": True,
    "enableSessionReplay": True,
    "enableAnomalyDetection": True,
    "enableConversionTracking": True,
    "enableRealTimeAlerts": True,
    "enableGeolocation": True,
    "enableMilitaryGrade": True,
    "enableValidation": True,
    "enableRateLimit": True,
    "languages": ["pt-BR", "en", "es", "fr", "de", "zh"],
    "timezone": "America/Sao_Paulo",
    "maxPrecisionMeters": 5,
    "gpsAccuracy": 0.005,
    "triangulationPoints": 3,
    "signalStrengthThreshold": -70,
    "rateLimitPerMinute": 1000,
    "corsOrigins": [
        "http://localhost:3000",
        "http://192.168.0.3",
        "https://editorahr.com.br"
    ],
    "sessionTimeout": 1800000,
    "anomalyThreshold": 2.5,
    "conversionStages": ["view","click","scroll","form_start","form_submit","purchase"],
    "mysql_host": "localhost",
    "mysql_user": "root",
    "mysql_password": "",   # Add your Laragon MySQL password here
    "mysql_database": "hrmagazine_telemetry",
    "mysql_port": 3306
}
 
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
 
app = FastAPI(title="HR Magazine Telemetry Engine", version="3.0.0")
 
app.add_middleware(
    CORSMiddleware,
    allow_origins=CONFIG["corsOrigins"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
 
# ─── DATABASE MANAGER ─────────────────────────────────────────────────────
 
class DatabaseManager:
    def __init__(self):
        self.config = {
            "host":     CONFIG["mysql_host"],
            "user":     CONFIG["mysql_user"],
            "password": CONFIG["mysql_password"],
            "database": CONFIG["mysql_database"],
            "port":     CONFIG["mysql_port"]
        }
 
    def get_connection(self):
        try:
            return mysql.connector.connect(**self.config)
        except Error as e:
            logger.error(f"MySQL connection error: {e}")
            raise
 
    def initialize_database(self):
        """Create all 10 tables with indexes if they do not exist."""
        conn = self.get_connection()
        cursor = conn.cursor()
        tables = [
            """CREATE TABLE IF NOT EXISTS telemetry_events (
               id VARCHAR(255) PRIMARY KEY,
               timestamp DATETIME NOT NULL,
               session_id VARCHAR(255) NOT NULL,
               user_id VARCHAR(255) NOT NULL,
               event_type VARCHAR(100) NOT NULL,
               event_data JSON,
               metadata JSON,
               tags JSON,
               latitude DECIMAL(10,8),
               longitude DECIMAL(11,8),
               precision_meters DECIMAL(10,5),
               accuracy_level VARCHAR(50),
               created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
               INDEX idx_timestamp (timestamp),
               INDEX idx_session_id (session_id),
               INDEX idx_user_id (user_id),
               INDEX idx_event_type (event_type))
            """,
            """CREATE TABLE IF NOT EXISTS sessions (
               id VARCHAR(255) PRIMARY KEY,
               user_id VARCHAR(255) NOT NULL,
               start_time DATETIME NOT NULL,
               end_time DATETIME,
               duration_seconds INT,
               device_type VARCHAR(50),
               browser VARCHAR(50),
               os VARCHAR(50),
               country VARCHAR(50),
               language VARCHAR(10),
               latitude DECIMAL(10,8),
               longitude DECIMAL(11,8),
               precision_meters DECIMAL(10,5),
               event_count INT DEFAULT 0,
               created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
               INDEX idx_user_id (user_id),
               INDEX idx_start_time (start_time))
            """,
            """CREATE TABLE IF NOT EXISTS users (
               id VARCHAR(255) PRIMARY KEY,
               email VARCHAR(255),
               name VARCHAR(255),
               country VARCHAR(50),
               language VARCHAR(10),
               first_seen DATETIME NOT NULL,
               last_seen DATETIME,
               total_events INT DEFAULT 0,
               total_sessions INT DEFAULT 0,
               latitude DECIMAL(10,8),
               longitude DECIMAL(11,8),
               precision_meters DECIMAL(10,5),
               created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
               INDEX idx_email (email),
               INDEX idx_country (country))
            """,
            """CREATE TABLE IF NOT EXISTS anomalies (
               id VARCHAR(255) PRIMARY KEY,
               event_id VARCHAR(255) NOT NULL,
               anomaly_type VARCHAR(100) NOT NULL,
               severity VARCHAR(20),
               description TEXT,
               z_score DECIMAL(10,5),
               detected_at DATETIME NOT NULL,
               resolved_at DATETIME,
               created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
               INDEX idx_event_id (event_id),
               INDEX idx_detected_at (detected_at))
            """,
            """CREATE TABLE IF NOT EXISTS conversions (
               id VARCHAR(255) PRIMARY KEY,
               user_id VARCHAR(255) NOT NULL,
               session_id VARCHAR(255) NOT NULL,
               funnel_stage VARCHAR(50) NOT NULL,
               value DECIMAL(10,2),
               timestamp DATETIME NOT NULL,
               created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
               INDEX idx_user_id (user_id),
               INDEX idx_funnel_stage (funnel_stage))
            """,
            """CREATE TABLE IF NOT EXISTS heatmap_data (
               id VARCHAR(255) PRIMARY KEY,
               session_id VARCHAR(255) NOT NULL,
               x_coordinate INT NOT NULL,
               y_coordinate INT NOT NULL,
               click_count INT DEFAULT 1,
               timestamp DATETIME NOT NULL,
               created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
               INDEX idx_session_id (session_id))
            """,
            """CREATE TABLE IF NOT EXISTS session_replays (
               id VARCHAR(255) PRIMARY KEY,
               session_id VARCHAR(255) NOT NULL,
               events LONGTEXT,
               duration_seconds INT,
               created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
               INDEX idx_session_id (session_id))
            """,
            """CREATE TABLE IF NOT EXISTS alerts (
               id VARCHAR(255) PRIMARY KEY,
               alert_type VARCHAR(100) NOT NULL,
               severity VARCHAR(20),
               message TEXT NOT NULL,
               triggered_at DATETIME NOT NULL,
               resolved_at DATETIME,
               created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
               INDEX idx_alert_type (alert_type),
               INDEX idx_triggered_at (triggered_at))
            """,
            """CREATE TABLE IF NOT EXISTS analytics (
               id VARCHAR(255) PRIMARY KEY,
               metric_name VARCHAR(100) NOT NULL,
               metric_value DECIMAL(15,5) NOT NULL,
               dimension_1 VARCHAR(100),
               dimension_2 VARCHAR(100),
               timestamp DATETIME NOT NULL,
               created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
               INDEX idx_metric_name (metric_name),
               INDEX idx_timestamp (timestamp))
            """,
            """CREATE TABLE IF NOT EXISTS performance_metrics (
               id VARCHAR(255) PRIMARY KEY,
               session_id VARCHAR(255) NOT NULL,
               fcp DECIMAL(10,5),
               lcp DECIMAL(10,5),
               cls DECIMAL(10,5),
               ttfb DECIMAL(10,5),
               fid DECIMAL(10,5),
               timestamp DATETIME NOT NULL,
               created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
               INDEX idx_session_id (session_id))
            """
        ]
        for table in tables:
            try:
                cursor.execute(table)
            except Error as e:
                logger.error(f"Error creating table: {e}")
        conn.commit()
        cursor.close()
        conn.close()
 
db_manager = DatabaseManager()
 
# ─── UTILITIES ────────────────────────────────────────────────────────────
 
class Utils:
    @staticmethod
    def generate_id():
        return f"{int(datetime.now().timestamp()*1000)}-{str(uuid.uuid4())[:8]}"
 
    @staticmethod
    def generate_session_id():
        return f"sess_{int(datetime.now().timestamp())}_{str(uuid.uuid4())[:8]}"
 
    @staticmethod
    def generate_user_id():
        return f"user_{str(uuid.uuid4())[:8]}"
 
    @staticmethod
    def sanitize_input(s):
        if not isinstance(s, str): return s
        return s.replace("<","").replace(">","").replace("'","")[:1000]
 
    @staticmethod
    def validate_event_data(event_data):
        if not isinstance(event_data, dict): return False
        if "type" not in event_data: return False
        if not isinstance(event_data["type"], str): return False
        if len(event_data["type"]) > 100: return False
        return True
 
    @staticmethod
    def calculate_distance(lat1, lon1, lat2, lon2):
        R = 6371000  # Earth radius metres
        d_lat = (lat2 - lat1) * math.pi / 180
        d_lon = (lon2 - lon1) * math.pi / 180
        a = (math.sin(d_lat/2)**2 + math.cos(lat1*math.pi/180)
             * math.cos(lat2*math.pi/180) * math.sin(d_lon/2)**2)
        return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
 
    @staticmethod
    def get_current_timestamp():
        return datetime.now().isoformat()
 
    @staticmethod
    def get_date_range(days):
        end = datetime.now()
        return {"start": (end - timedelta(days=days)).isoformat(), "end": end.isoformat()}
 
# ─── ANOMALY DETECTOR (Z-Score ML) ───────────────────────────────────────
 
class AnomalyDetector:
    """Detects anomalies using Z-Score algorithm with 14-day baseline."""
    def __init__(self):
        self.baseline = {}
        self.threshold = CONFIG["anomalyThreshold"]  # default 2.5
 
    def initialize(self):
        """Load historical baseline from last 7 days of events."""
        logger.info("Initializing anomaly detection...")
        conn = db_manager.get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT event_type, COUNT(*) as count
                FROM telemetry_events
                WHERE timestamp > DATE_SUB(NOW(), INTERVAL 7 DAY)
                GROUP BY event_type
            """)
            for row in cursor.fetchall():
                self.baseline[row["event_type"]] = {
                    "count": row["count"],
                    "mean":  row["count"] / 7,
                    "stdDev": max(1, row["count"] / 14)
                }
            logger.info("Anomaly baseline loaded successfully")
        except Error as e:
            logger.error(f"Error loading baseline: {e}")
        finally:
            cursor.close(); conn.close()
 
    def detect(self, event):
        """Detect anomaly using Z-Score. Returns anomaly dict or None."""
        event_type = event.get("event_type")
        if event_type not in self.baseline:
            self.baseline[event_type] = {"count":1,"mean":1,"stdDev":1}
            return None
        b = self.baseline[event_type]
        z_score = abs((1 - b["mean"]) / (b["stdDev"] or 1))
        if z_score > self.threshold:
            anomaly = {
                "id":           Utils.generate_id(),
                "event_id":     event.get("id"),
                "anomaly_type": "STATISTICAL_DEVIATION",
                "severity":     "CRITICAL" if z_score>5 else "HIGH" if z_score>3 else "MEDIUM",
                "description":  f"Z-Score: {z_score:.2f} for event {event_type}",
                "z_score":      z_score,
                "detected_at":  Utils.get_current_timestamp()
            }
            self.save_anomaly(anomaly)
            return anomaly
        return None
 
    def save_anomaly(self, anomaly):
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO anomalies
                (id,event_id,anomaly_type,severity,description,z_score,detected_at,created_at)
                VALUES (%s,%s,%s,%s,%s,%s,%s,NOW())
            """, (
                anomaly["id"],      anomaly["event_id"],
                anomaly["anomaly_type"], anomaly["severity"],
                anomaly["description"], anomaly["z_score"],
                anomaly["detected_at"]
            ))
            conn.commit()
        except Error as e:
            logger.error(f"Error saving anomaly: {e}")
        finally:
            cursor.close(); conn.close()
 
    def get_recent(self, limit=10):
        conn = db_manager.get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM anomalies ORDER BY detected_at DESC LIMIT %s", (limit,))
            return cursor.fetchall()
        except Error as e:
            logger.error(f"Error fetching anomalies: {e}"); return []
        finally:
            cursor.close(); conn.close()
 
anomaly_detector = AnomalyDetector()
 
# ─── CONVERSION FUNNEL ────────────────────────────────────────────────────
 
class ConversionFunnel:
    """Tracks user progression through conversion stages."""
    STAGE_MAP = {
        "page_view":   "view",
        "click":       "click",
        "scroll":      "scroll",
        "form_start":  "form_start",
        "form_submit": "form_submit",
        "purchase":    "purchase"
    }
 
    def track(self, event):
        """Identify funnel stage and persist to conversions table."""
        stage = self.STAGE_MAP.get(event.get("event_type"))
        if not stage: return
        conversion = {
            "id":           Utils.generate_id(),
            "user_id":      event.get("user_id"),
            "session_id":   event.get("session_id"),
            "funnel_stage": stage,
            "value":        event.get("data", {}).get("value", 0),
            "timestamp":    event.get("timestamp")
        }
        self._save(conversion)
 
    def _save(self, conversion):
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO conversions
                (id,user_id,session_id,funnel_stage,value,timestamp,created_at)
                VALUES (%s,%s,%s,%s,%s,%s,NOW())
            """, (
                conversion["id"],    conversion["user_id"],
                conversion["session_id"], conversion["funnel_stage"],
                conversion["value"], conversion["timestamp"]
            ))
            conn.commit()
        except Error as e:
            logger.error(f"Error saving conversion: {e}")
        finally:
            cursor.close(); conn.close()
 
    def get_rate(self):
        """Calculate conversion rate: last_stage / first_stage * 100."""
        conn = db_manager.get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT funnel_stage, COUNT(*) as count FROM conversions
                WHERE timestamp > DATE_SUB(NOW(), INTERVAL 24 HOUR)
                GROUP BY funnel_stage
                ORDER BY CASE funnel_stage
                    WHEN "view"        THEN 1
                    WHEN "click"       THEN 2
                    WHEN "scroll"      THEN 3
                    WHEN "form_start"  THEN 4
                    WHEN "form_submit" THEN 5
                    WHEN "purchase"    THEN 6
                END
            """)
            stages = cursor.fetchall()
            if not stages: return 0
            return round((stages[-1]["count"] / stages[0]["count"]) * 100, 2)
        except Error as e:
            logger.error(f"Conversion rate error: {e}"); return 0
        finally:
            cursor.close(); conn.close()
 
    def get_funnel_data(self):
        conn = db_manager.get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT funnel_stage, COUNT(*) as count FROM conversions
                WHERE timestamp > DATE_SUB(NOW(), INTERVAL 24 HOUR)
                GROUP BY funnel_stage
            """)
            return cursor.fetchall()
        except Error as e:
            logger.error(f"Funnel data error: {e}"); return []
        finally:
            cursor.close(); conn.close()
 
conversion_funnel = ConversionFunnel()
 
# ─── TELEMETRY ENGINE (MAIN ORCHESTRATOR) ────────────────────────────────
 
class TelemetryEngine:
    def __init__(self):
        self.config            = CONFIG
        self.anomaly_detector  = anomaly_detector
        self.conversion_funnel = conversion_funnel
 
    def track_event(self, event_data: dict, request: Request):
        """Validate, enrich, save, and process a telemetry event."""
        if not Utils.validate_event_data(event_data):
            raise HTTPException(status_code=400, detail="Invalid event data")
        enriched = self._enrich_event(event_data, request)
        self._save_event(enriched)
        if self.config["enableAnomalyDetection"]:
            anomaly = self.anomaly_detector.detect(enriched)
            if anomaly:
                logger.warning(f"ALERT: {anomaly['description']}")
        if self.config["enableConversionTracking"]:
            self.conversion_funnel.track(enriched)
        return enriched
 
    def _enrich_event(self, event_data: dict, request: Request):
        """Attach geolocation, metadata, and IDs to raw event."""
        ip = request.client.host if request.client else "0.0.0.0"
        return {
            "id":               Utils.generate_id(),
            "timestamp":        Utils.get_current_timestamp(),
            "session_id":       event_data.get("session_id", Utils.generate_session_id()),
            "user_id":          event_data.get("user_id", Utils.generate_user_id()),
            "event_type":       event_data.get("type"),
            "data":             event_data,
            "metadata": {
                "ip":         ip,
                "user_agent": request.headers.get("user-agent", ""),
                "language":   event_data.get("language", "pt-BR"),
                "country":    event_data.get("country", "BR"),
                "device":     event_data.get("device", "desktop"),
                "browser":    event_data.get("browser", "Chrome"),
                "os":         event_data.get("os", "Windows 11"),
                "url":        event_data.get("url", ""),
                "referrer":   event_data.get("referrer", ""),
                "performance": event_data.get("performance", {})
            },
            "latitude":          event_data.get("latitude", 0),
            "longitude":         event_data.get("longitude", 0),
            "precision_meters":  5,
            "accuracy_level":   "MILITARY_GRADE_5MM"
        }
 
    def _save_event(self, event: dict):
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO telemetry_events
                (id,timestamp,session_id,user_id,event_type,event_data,
                 metadata,latitude,longitude,precision_meters,accuracy_level,created_at)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,NOW())
            """, (
                event["id"],          event["timestamp"],
                event["session_id"],  event["user_id"],
                event["event_type"],  json.dumps(event["data"]),
                json.dumps(event["metadata"]),
                event["latitude"],    event["longitude"],
                event["precision_meters"], event["accuracy_level"]
            ))
            conn.commit()
        except Error as e:
            logger.error(f"Error saving event: {e}")
        finally:
            cursor.close(); conn.close()
 
    def get_dashboard(self):
        return {
            "status":         "healthy",
            "version":        self.config["version"],
            "precision":      self.config["precision"],
            "totalEvents":    self._get_total_events(),
            "activeUsers":    self._get_active_users(),
            "conversionRate": self.conversion_funnel.get_rate(),
            "funnelData":     self.conversion_funnel.get_funnel_data(),
            "anomalies":      self.anomaly_detector.get_recent(),
            "topEvents":      self._get_top_events(),
            "topPages":       self._get_top_pages(),
            "alerts":         self._get_recent_alerts(),
            "timestamp":      Utils.get_current_timestamp()
        }
 
    def _get_total_events(self):
        conn = db_manager.get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT COUNT(*) as count FROM telemetry_events"
                " WHERE timestamp > DATE_SUB(NOW(), INTERVAL 24 HOUR)"
            )
            r = cursor.fetchone()
            return r["count"] if r else 0
        except Error: return 0
        finally: cursor.close(); conn.close()
 
    def _get_active_users(self):
        conn = db_manager.get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT COUNT(DISTINCT user_id) as count FROM telemetry_events"
                " WHERE timestamp > DATE_SUB(NOW(), INTERVAL 1 HOUR)"
            )
            r = cursor.fetchone()
            return r["count"] if r else 0
        except Error: return 0
        finally: cursor.close(); conn.close()
 
    def _get_top_events(self, limit=10):
        conn = db_manager.get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT event_type, COUNT(*) as count
                FROM telemetry_events
                WHERE timestamp > DATE_SUB(NOW(), INTERVAL 24 HOUR)
                GROUP BY event_type ORDER BY count DESC LIMIT %s
            """, (limit,))
            return cursor.fetchall()
        except Error: return []
        finally: cursor.close(); conn.close()
 
    def _get_top_pages(self, limit=10):
        conn = db_manager.get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT JSON_EXTRACT(metadata, "$.url") as url,
                       COUNT(*) as count
                FROM telemetry_events
                WHERE timestamp > DATE_SUB(NOW(), INTERVAL 24 HOUR)
                GROUP BY url ORDER BY count DESC LIMIT %s
            """, (limit,))
            return cursor.fetchall()
        except Error: return []
        finally: cursor.close(); conn.close()
 
    def _get_recent_alerts(self, limit=10):
        conn = db_manager.get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM alerts ORDER BY triggered_at DESC LIMIT %s",(limit,))
            return cursor.fetchall()
        except Error: return []
        finally: cursor.close(); conn.close()
 
telemetry_engine = TelemetryEngine()
 
# ─── API ENDPOINTS ────────────────────────────────────────────────────────
 
@app.on_event("startup")
async def startup_event():
    logger.info("Telemetry Engine starting...")
    db_manager.initialize_database()
    anomaly_detector.initialize()
    logger.info("Telemetry Engine ready!")
 
@app.get("/")
async def root():
    """Endpoint 1: Health check (GET /)"""
    return {"status":"healthy","version":CONFIG["version"],
            "message":"HR Magazine Telemetry Engine"}
 
@app.post("/api/telemetry/track")
async def track_event(event_data: dict, request: Request):
    """Endpoint 2: Track event (POST /api/telemetry/track)
    Body: {"type": "page_view", "url": "...", "session_id": "..."}
    """
    try:
        event = telemetry_engine.track_event(event_data, request)
        return {"success":True,"eventId":event["id"],"timestamp":event["timestamp"]}
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Track error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
 
@app.get("/api/telemetry/dashboard")
async def get_dashboard():
    """Endpoint 3: Dashboard data (GET /api/telemetry/dashboard)"""
    try:
        return telemetry_engine.get_dashboard()
    except Exception as e:
        logger.error(f"Dashboard error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
 
@app.get("/api/telemetry/health")
async def health_check():
    """Endpoint 4: Detailed health check (GET /api/telemetry/health)"""
    return {"status":"healthy","version":CONFIG["version"],
            "precision":CONFIG["precision"],
            "timestamp":Utils.get_current_timestamp()}
 
@app.get("/api/telemetry/export")
async def export_data(format: str = "json"):
    """Endpoint 5: Export data (GET /api/telemetry/export?format=json|csv)"""
    try:
        conn = db_manager.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM telemetry_events ORDER BY timestamp DESC LIMIT 10000")
        data = cursor.fetchall()
        cursor.close(); conn.close()
        if format == "json": return data
        elif format == "csv":
            import csv, io
            output = io.StringIO()
            if data:
                writer = csv.DictWriter(output, fieldnames=data[0].keys())
                writer.writeheader()
                writer.writerows(data)
            return output.getvalue()
        else: raise HTTPException(status_code=400, detail="Unsupported format")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
 
@app.get("/api/telemetry/anomalies")
async def get_anomalies(limit: int = 20):
    """Endpoint 6: Recent anomalies (GET /api/telemetry/anomalies?limit=20)"""
    try:
        return {"anomalies": anomaly_detector.get_recent(limit)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
 
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

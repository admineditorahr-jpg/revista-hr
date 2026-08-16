
# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURAÇÕES CENTRALIZADAS - HR MAGAZINE IA DO BEM
# ═══════════════════════════════════════════════════════════════════════════

import os
from datetime import datetime

# ─── SERVIDOR ─── 
SERVER_CONFIG = {
    "host": "0.0.0.0",
    "port": 8000,
    "debug": False,
    "reload": False,
    "workers": 4,
    "timeout": 120,
    "keepalive": 5
}

# ─── BANCO DE DADOS ─── 
DATABASE_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",  # Adicione sua senha do Laragon MySQL aqui
    "database": "hrmagazine_telemetry",
    "port": 3306,
    "charset": "utf8mb4",
    "autocommit": True,
    "pool_size": 10,
    "max_overflow": 20
}

# ─── TELEMETRIA ─── 
TELEMETRY_CONFIG = {
    "enabled": True,
    "batch_size": 100,
    "batch_timeout": 5,  # segundos
    "data_retention_days": 90,
    "precision_meters": 5,
    "accuracy_level": "MILITARY_GRADE_5MM",
    "enable_geolocation": True,
    "enable_anomaly_detection": True,
    "enable_conversion_tracking": True,
    "enable_session_replay": True,
    "enable_heatmap": True,
    "anomaly_threshold": 2.5,
    "rate_limit_per_minute": 1000
}

# ─── IA WILL ─── 
IA_CONFIG = {
    "model": "gpt-4",  # ou "gpt-3.5-turbo" para economia
    "temperature": 0.7,
    "max_tokens": 500,
    "language": "pt-BR",
    "timeout": 30,
    "retry_attempts": 3,
    "retry_delay": 1,
    "enable_memory": True,
    "memory_size": 10,  # últimas 10 mensagens
    "topics": [
        "saneamento_basico",
        "medicina_popular",
        "vacinas",
        "cozinha_solidaria",
        "bem_estar",
        "saude_mental",
        "qualidade_vida"
    ]
}

# ─── REVISTA ─── 
MAGAZINE_CONFIG = {
    "title": "HR Magazine - IA do Bem",
    "edition": 45,
    "language": "pt-BR",
    "timezone": "America/Sao_Paulo",
    "min_pages": 50,
    "max_pages": 300,
    "default_pages": 60,
    "image_format": "jpg",
    "image_quality": 95,
    "sound_enabled": True,
    "sound_file": "virada.mp3",
    "target_audience": "60+",
    "target_readers": 6000000,
    "self_funded": True,
    "no_sponsorship": True
}

# ─── DISPOSITIVOS ─── 
DEVICE_CONFIG = {
    "desktop": {
        "min_width": 1024,
        "flipbook_width": "85vw",
        "flipbook_height": "80vh",
        "ia_width": "350px",
        "layout": "horizontal"
    },
    "tablet": {
        "min_width": 768,
        "flipbook_width": "100vw",
        "flipbook_height": "60vh",
        "ia_width": "100%",
        "layout": "vertical"
    },
    "mobile": {
        "min_width": 320,
        "flipbook_width": "100vw",
        "flipbook_height": "70vh",
        "ia_width": "100%",
        "layout": "vertical",
        "ia_hidden": True
    }
}

# ─── IDIOMAS ─── 
LANGUAGES = {
    "pt-BR": "Português (Brasil)",
    "en": "English",
    "es": "Español",
    "fr": "Français",
    "de": "Deutsch",
    "zh": "中文"
}

# ─── CORS ─── 
CORS_CONFIG = {
    "allow_origins": [
        "http://localhost:3000",
        "http://localhost:5000",
        "http://localhost:8000",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5000",
        "http://127.0.0.1:8000",
        "http://192.168.0.3",
        "https://editorahr.com.br",
        "https://www.editorahr.com.br",
        "https://revista-hr.vercel.app"
    ],
    "allow_credentials": True,
    "allow_methods": ["*"],
    "allow_headers": ["*"]
}

# ─── CAMINHOS ─── 
PATHS = {
    "base": os.path.dirname(os.path.abspath(__file__)),
    "media": os.path.join(os.path.dirname(os.path.abspath(__file__)), "media"),
    "images": os.path.join(os.path.dirname(os.path.abspath(__file__)), "media", "imagens"),
    "sounds": os.path.join(os.path.dirname(os.path.abspath(__file__)), "media", "sons"),
    "logs": os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs"),
    "cache": os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache")
}

# ─── LOGGING ─── 
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": os.path.join(PATHS["logs"], "hrmagazine.log"),
    "max_bytes": 10485760,  # 10MB
    "backup_count": 5
}

# ─── CACHE ─── 
CACHE_CONFIG = {
    "enabled": True,
    "ttl": 3600,  # 1 hora
    "backend": "memory",  # ou "redis"
    "redis_url": "redis://localhost:6379/0"
}

# ─── SEGURANÇA ─── 
SECURITY_CONFIG = {
    "enable_rate_limiting": True,
    "rate_limit_per_minute": 1000,
    "enable_input_validation": True,
    "enable_sql_injection_protection": True,
    "enable_xss_protection": True,
    "enable_cors": True,
    "secret_key": "your-secret-key-here-change-in-production",
    "jwt_algorithm": "HS256",
    "jwt_expiration_hours": 24
}

# ─── NOTIFICAÇÕES ─── 
NOTIFICATION_CONFIG = {
    "enabled": True,
    "email_enabled": False,  # Ativar quando tiver email configurado
    "sms_enabled": False,
    "push_enabled": False,
    "webhook_enabled": True,
    "webhook_url": "http://localhost:5000/webhooks/telemetry"
}

# ─── FEATURES ─── 
FEATURES = {
    "flipbook_3d": True,
    "ia_will": True,
    "telemetry": True,
    "analytics": True,
    "heatmap": True,
    "session_replay": True,
    "anomaly_detection": True,
    "conversion_tracking": True,
    "real_time_alerts": True,
    "export_data": True,
    "multi_language": True,
    "dark_mode": True,
    "responsive_design": True
}

# ─── VERSÃO ─── 
VERSION = "1.0.0"
BUILD_DATE = datetime.now().isoformat()
ENVIRONMENT = "production"

# ─── FUNÇÃO AUXILIAR ─── 
def get_config(key, default=None):
    """Obtém configuração por chave (suporta notação de ponto)"""
    configs = {
        "server": SERVER_CONFIG,
        "database": DATABASE_CONFIG,
        "telemetry": TELEMETRY_CONFIG,
        "ia": IA_CONFIG,
        "magazine": MAGAZINE_CONFIG,
        "device": DEVICE_CONFIG,
        "cors": CORS_CONFIG,
        "logging": LOGGING_CONFIG,
        "cache": CACHE_CONFIG,
        "security": SECURITY_CONFIG,
        "notification": NOTIFICATION_CONFIG,
        "features": FEATURES
    }
    
    if "." in key:
        parts = key.split(".")
        value = configs.get(parts[0], {})
        for part in parts[1:]:
            value = value.get(part, {})
        return value if value else default
    
    return configs.get(key, default)


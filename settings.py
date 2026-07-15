import logging
from config import settings

# Configure logging standards (PEP8 compliant)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("platform_logs.log", encoding="utf-8")
    ]
)

logger = logging.getLogger("upsc_master_platform")

# Active Exam List configurations
SUPPORTED_EXAMS = [
    "UPSC CSE", "HCS", "UKPSC", "HPPSC", "Punjab PCS", "UPPSC", 
    "RPSC", "BPSC", "MPPSC", "CGPSC", "GPSC", "JPSC", 
    "OPSC", "MPSC", "KPSC", "APPSC", "TSPSC", "TNPSC", "Kerala PSC"
]

# Database settings mappings
DB_CONFIG = {
    "url": settings.DATABASE_URL,
    "echo": False,
    "future": True
}

# Redis connection configurations
REDIS_CONFIG = {
    "url": settings.REDIS_URL,
    "decode_responses": True
}


import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[1]
PROJECT_DIR = BASE_DIR.parent

load_dotenv(BASE_DIR / ".env")

APP_NAME = "CreditRisk Analytics"

SSAS_SERVER = os.getenv(
    "SSAS_SERVER", r"ASUS_ONS\SSASDEV"
)

SSAS_DATABASE = os.getenv(
    "SSAS_DATABASE", "CreditRisk_SSAS"
)

SSAS_CUBE = os.getenv(
    "SSAS_CUBE", "CreditRisk_Cube"
)

ADOMD_PATH = os.getenv(
    "ADOMD_PATH",
    r"C:\Program Files\Microsoft.NET\ADOMD.NET"
    r"\170\Microsoft.AnalysisServices.AdomdClient.dll"
)

CONNECTION_STRING = (
    f"Data Source={SSAS_SERVER};"
    f"Initial Catalog={SSAS_DATABASE};"
    "Integrated Security=SSPI;"
)

EXPERIMENTS_DIR = PROJECT_DIR / "experiments"
FINAL_RESULTS_DIR = EXPERIMENTS_DIR / "final_results"

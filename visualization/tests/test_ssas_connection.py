
import clr

ADOMD_PATH = (
    r"C:\Program Files\Microsoft.NET\ADOMD.NET"
    r"\170\Microsoft.AnalysisServices.AdomdClient.dll"
)

clr.AddReference(ADOMD_PATH)

from Microsoft.AnalysisServices.AdomdClient import AdomdConnection

SERVER = r"ASUS_ONS\SSASDEV"
DATABASE = "CreditRisk_SSAS"

CONNECTION_STRING = (
    f"Data Source={SERVER};"
    f"Initial Catalog={DATABASE};"
    "Integrated Security=SSPI;"
)

connection = AdomdConnection(CONNECTION_STRING)

try:
    connection.Open()

    print("Connexion SSAS reussie")
    print("Serveur configure :", SERVER)
    print("Base configuree :", DATABASE)
    print("Etat :", connection.State)
    print("Version :", connection.ServerVersion)

finally:
    connection.Dispose()
    print("Connexion fermee")

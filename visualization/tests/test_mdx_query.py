
import clr

clr.AddReference(
    r"C:\Program Files\Microsoft.NET\ADOMD.NET"
    r"\170\Microsoft.AnalysisServices.AdomdClient.dll"
)

from Microsoft.AnalysisServices.AdomdClient import AdomdConnection

connection = AdomdConnection(
    r"Data Source=ASUS_ONS\SSASDEV;"
    "Initial Catalog=CreditRisk_SSAS;"
    "Integrated Security=SSPI;"
)

mdx_query = """
SELECT
{
    [Measures].[Credit Count],
    [Measures].[Credit Amount],
    [Measures].[Actual Risk],
    [Measures].[Predicted Risk]
} ON COLUMNS
FROM [CreditRisk_Cube]
"""

try:
    connection.Open()

    command = connection.CreateCommand()
    command.CommandText = mdx_query

    reader = command.ExecuteReader()

    try:
        while reader.Read():
            for i in range(reader.FieldCount):
                print(
                    reader.GetName(i),
                    "=",
                    reader.GetValue(i)
                )
    finally:
        reader.Dispose()
        command.Dispose()

finally:
    connection.Dispose()

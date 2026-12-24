
# =====================================================
# E02 - Benchmark OLTP / DW / SSAS
# Operation OLAP : Dice
# Volume : 10000 credits
# Conditions : Warm et Cold
# Compatible Windows PowerShell 5.1
# =====================================================

$ErrorActionPreference = "Stop"

# 1. Bibliotheques

Add-Type -AssemblyName System.Data

Add-Type -Path "C:\Program Files\Microsoft.NET\ADOMD.NET\170\Microsoft.AnalysisServices.AdomdClient.dll"

# 2. Configuration

$OutputDir = "D:\ITBS\3BI\SSASProject\SSAS-CreditRisk\experiments"

$Volume = 100000
$Warmup = 2
$Iterations = 20
$ExpectedRows = 4
$ExpectedColumns = 8

$Engines = @("OLTP", "DW", "SSAS")

$Results = @()

New-Item -ItemType Directory -Path $OutputDir -Force | Out-Null

# 3. Connexions

$OltpConnection = New-Object System.Data.SqlClient.SqlConnection

$OltpConnection.ConnectionString = "Server=ASUS_ONS;Database=CreditRisk_OLTP_100K;Integrated Security=True;TrustServerCertificate=True;"

$DwConnection = New-Object System.Data.SqlClient.SqlConnection

$DwConnection.ConnectionString = "Server=ASUS_ONS;Database=CreditRisk_DW_100K;Integrated Security=True;TrustServerCertificate=True;"

$SsasConnection = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection

$SsasConnection.ConnectionString = "Data Source=ASUS_ONS\SSASDEV;Initial Catalog=CreditRisk_SSAS_100K;Integrated Security=SSPI;"

# 4. Requete OLTP

$OltpQuery = @"
WITH CreditSegments AS
(
    SELECT
        cr.Credit_ID,
        cr.Credit_Amount,
        cr.Actual_Risk,
        p.Predicted_Risk,

        CASE
            WHEN c.Age BETWEEN 19 AND 24 THEN '19-24'
            WHEN c.Age BETWEEN 25 AND 34 THEN '25-34'
            WHEN c.Age BETWEEN 35 AND 44 THEN '35-44'
            WHEN c.Age BETWEEN 45 AND 54 THEN '45-54'
            ELSE '55+'
        END AS Age_Band,

        CASE
            WHEN cr.Duration <= 12 THEN 'Court'
            WHEN cr.Duration <= 36 THEN 'Moyen'
            ELSE 'Long'
        END AS Duration_Group

    FROM dbo.Credit cr

    INNER JOIN dbo.Client c
        ON cr.Client_ID = c.Client_ID

    INNER JOIN dbo.Prediction p
        ON cr.Credit_ID = p.Credit_ID

    WHERE p.Model_Version = 12
)

SELECT
    Age_Band,
    Duration_Group,
    COUNT(*) AS Credit_Count,
    SUM(Credit_Amount) AS Credit_Amount,
    SUM(CAST(Actual_Risk AS INT)) AS Actual_Risk,
    SUM(CAST(Predicted_Risk AS INT)) AS Predicted_Risk,

    CAST(
        100.0 * SUM(CAST(Actual_Risk AS INT))
        / NULLIF(COUNT(*), 0)
        AS DECIMAL(10,2)
    ) AS Taux_Bad_Reel,

    CAST(
        100.0 * SUM(CAST(Predicted_Risk AS INT))
        / NULLIF(COUNT(*), 0)
        AS DECIMAL(10,2)
    ) AS Taux_Bad_Predit

FROM CreditSegments

WHERE Age_Band IN ('19-24', '25-34')
AND Duration_Group IN ('Moyen', 'Long')

GROUP BY
    Age_Band,
    Duration_Group

ORDER BY
    Age_Band,
    CASE Duration_Group
        WHEN 'Moyen' THEN 1
        WHEN 'Long' THEN 2
    END;
"@

# 5. Requete Data Warehouse

$DwQuery = @"
SELECT
    c.Age_Band,
    cr.Duration_Group,

    SUM(f.Credit_Count) AS Credit_Count,
    SUM(f.Credit_Amount) AS Credit_Amount,
    SUM(f.Actual_Risk) AS Actual_Risk,
    SUM(f.Predicted_Risk) AS Predicted_Risk,

    CAST(
        100.0 * SUM(f.Actual_Risk)
        / NULLIF(SUM(f.Credit_Count), 0)
        AS DECIMAL(10,2)
    ) AS Taux_Bad_Reel,

    CAST(
        100.0 * SUM(f.Predicted_Risk)
        / NULLIF(SUM(f.Credit_Count), 0)
        AS DECIMAL(10,2)
    ) AS Taux_Bad_Predit

FROM dbo.Fact_Credit_Risk f

INNER JOIN dbo.Dim_Client c
    ON f.Client_SK = c.Client_SK

INNER JOIN dbo.Dim_Credit cr
    ON f.Credit_SK = cr.Credit_SK

WHERE c.Age_Band IN ('19-24', '25-34')
AND cr.Duration_Group IN ('Moyen', 'Long')

GROUP BY
    c.Age_Band,
    cr.Duration_Group

ORDER BY
    MIN(c.Age_Band_Order),
    MIN(cr.Duration_Group_Order);
"@

# 6. Requete SSAS

$MdxQuery = @"
SELECT
{
    [Measures].[Credit Count],
    [Measures].[Credit Amount],
    [Measures].[Actual Risk],
    [Measures].[Predicted Risk],
    [Measures].[Taux Bad Reel],
    [Measures].[Taux Bad Predit]
} ON COLUMNS,

NON EMPTY
CrossJoin(
    Filter(
        [Dim_Client].[Age Band].[Age Band].Members,
        [Dim_Client].[Age Band].CurrentMember.Name = "19-24"
        OR
        [Dim_Client].[Age Band].CurrentMember.Name = "25-34"
    ),
    Filter(
        [Dim_Credit].[Duration Group].[Duration Group].Members,
        [Dim_Credit].[Duration Group].CurrentMember.Name = "Moyen"
        OR
        [Dim_Credit].[Duration Group].CurrentMember.Name = "Long"
    )
) ON ROWS

FROM [CreditRisk_Cube];
"@

# 7. Fonction de vidage du cache SQL

function Clear-SqlCache {

    param($Connection)

    $CacheCommand = $Connection.CreateCommand()

    $CacheCommand.CommandText = @"
CHECKPOINT;
DBCC DROPCLEANBUFFERS WITH NO_INFOMSGS;
"@

    $CacheCommand.CommandTimeout = 120

    try {
        $null = $CacheCommand.ExecuteNonQuery()
    }
    finally {
        $CacheCommand.Dispose()
    }
}

# 8. Fonction de vidage du cache SSAS

function Clear-SsasCache {

    $CacheCommand = $SsasConnection.CreateCommand()

    $CacheCommand.CommandText = @"
<ClearCache xmlns="http://schemas.microsoft.com/analysisservices/2003/engine">
    <Object>
        <DatabaseID>CreditRisk_SSAS_100K</DatabaseID>
    </Object>
</ClearCache>
"@

    $CacheCommand.CommandTimeout = 120

    try {
        $null = $CacheCommand.ExecuteNonQuery()
    }
    finally {
        $CacheCommand.Dispose()
    }
}

# 9. Fonction commune de chronometrage

function Measure-Query {

    param(
        [string]$Engine,
        [string]$Cache,
        [int]$Execution,
        [int]$Position,
        [bool]$IsWarmup
    )

    $Command = $Commands[$Engine]

    # Vidage du cache hors chronometrage

    if ($Cache -eq "Cold") {

        switch ($Engine) {

            "OLTP" {
                Clear-SqlCache -Connection $OltpConnection
            }

            "DW" {
                Clear-SqlCache -Connection $DwConnection
            }

            "SSAS" {
                Clear-SsasCache
            }
        }
    }

    $RowCount = 0
    $ColumnCount = 0
    $Reader = $null

    $Stopwatch = [System.Diagnostics.Stopwatch]::StartNew()

    try {

        $Reader = $Command.ExecuteReader()

        $ColumnCount = $Reader.FieldCount

        while ($Reader.Read()) {

            for ($j = 0; $j -lt $ColumnCount; $j++) {

                $null = $Reader.GetValue($j)
            }

            $RowCount++
        }
    }
    finally {

        if ($null -ne $Reader) {
            $Reader.Dispose()
        }

        $Stopwatch.Stop()
    }

    $ElapsedMs = $Stopwatch.Elapsed.TotalMilliseconds

    if ($RowCount -ne $ExpectedRows) {

        throw "$Engine : $RowCount lignes obtenues au lieu de $ExpectedRows."
    }

    if ($ColumnCount -ne $ExpectedColumns) {

        throw "$Engine : $ColumnCount colonnes obtenues au lieu de $ExpectedColumns."
    }

    if ($IsWarmup) {

        Write-Host "$Engine - Warmup $Execution : $([math]::Round($ElapsedMs,3)) ms"
    }
    else {

        Write-Host "$Cache - $Engine - Execution $Execution : $([math]::Round($ElapsedMs,3)) ms"

        [PSCustomObject]@{
            Experiment = "E02_Dice"
            Engine     = $Engine
            Volume     = $Volume
            Cache      = $Cache
            Execution  = $Execution
            Position   = $Position
            Time_ms    = $ElapsedMs
            Rows       = $RowCount
            Columns    = $ColumnCount
        }
    }
}

# 10. Ordres de passage des moteurs

$Orders = @(
    ,@("OLTP", "DW", "SSAS")
    ,@("OLTP", "SSAS", "DW")
    ,@("DW", "OLTP", "SSAS")
    ,@("DW", "SSAS", "OLTP")
    ,@("SSAS", "OLTP", "DW")
    ,@("SSAS", "DW", "OLTP")
)

# 11. Execution du benchmark

$Commands = @{}

try {

    $OltpConnection.Open()
    $DwConnection.Open()
    $SsasConnection.Open()

    Write-Host "Les trois connexions sont ouvertes." -ForegroundColor Green

    $Commands["OLTP"] = $OltpConnection.CreateCommand()
    $Commands["OLTP"].CommandText = $OltpQuery

    $Commands["DW"] = $DwConnection.CreateCommand()
    $Commands["DW"].CommandText = $DwQuery

    $Commands["SSAS"] = $SsasConnection.CreateCommand()
    $Commands["SSAS"].CommandText = $MdxQuery

    foreach ($Engine in $Engines) {
        $Commands[$Engine].CommandTimeout = 120
    }

    # Preparation

    Write-Host "`n===== WARMUP =====" -ForegroundColor Cyan

    for ($i = 1; $i -le $Warmup; $i++) {

        foreach ($Engine in $Engines) {

            Measure-Query `
                -Engine $Engine `
                -Cache "Warm" `
                -Execution $i `
                -Position 0 `
                -IsWarmup $true
        }
    }

    # Mesures a cache chaud et froid

    foreach ($Cache in @("Warm", "Cold")) {

        Write-Host "`n===== BENCHMARK $Cache =====" -ForegroundColor Cyan

        for ($i = 1; $i -le $Iterations; $i++) {

            $OrderIndex = ($i - 1) % $Orders.Count

            $Order = $Orders[$OrderIndex]

            $Position = 0

            foreach ($Engine in $Order) {

                $Position++

                $Results += Measure-Query `
                    -Engine $Engine `
                    -Cache $Cache `
                    -Execution $i `
                    -Position $Position `
                    -IsWarmup $false
            }
        }
    }
}
finally {

    foreach ($Command in $Commands.Values) {
        $Command.Dispose()
    }

    $OltpConnection.Dispose()
    $DwConnection.Dispose()
    $SsasConnection.Dispose()
}

# 12. Verification du nombre de mesures

$ExpectedMeasurements = 3 * 2 * $Iterations

if ($Results.Count -ne $ExpectedMeasurements) {

    throw "Nombre de mesures incorrect : $($Results.Count)"
}

# 13. Calcul des statistiques

function Get-BenchmarkStatistics {

    param(
        [string]$Engine,
        [string]$Cache
    )

    $Values = @(
        $Results |
        Where-Object {
            $_.Engine -eq $Engine -and $_.Cache -eq $Cache
        } |
        ForEach-Object {
            [double]$_.Time_ms
        } |
        Sort-Object
    )

    $N = $Values.Count

    if ($N -ne $Iterations) {
        throw "$Engine / $Cache : nombre de mesures incorrect."
    }

    $Mean = ($Values | Measure-Object -Average).Average

    if ($N % 2 -eq 0) {

        $Middle = [int]($N / 2)

        $Median = ($Values[$Middle - 1] + $Values[$Middle]) / 2
    }
    else {

        $Median = $Values[[int][math]::Floor($N / 2)]
    }

    $SumSquared = 0.0

    foreach ($Value in $Values) {

        $SumSquared += [math]::Pow($Value - $Mean, 2)
    }

    $StdDev = [math]::Sqrt($SumSquared / ($N - 1))

    [PSCustomObject]@{
        Engine    = $Engine
        Volume    = $Volume
        Cache     = $Cache
        N         = $N
        Mean_ms   = $Mean
        Median_ms = $Median
        Min_ms    = $Values[0]
        Max_ms    = $Values[$N - 1]
        StdDev_ms = $StdDev
    }
}

$Statistics = @()

foreach ($Cache in @("Warm", "Cold")) {

    foreach ($Engine in $Engines) {

        $Statistics += Get-BenchmarkStatistics `
            -Engine $Engine `
            -Cache $Cache
    }
}

# 14. Comparaison des architectures

$Comparisons = @()

$Pairs = @(
    ,@("OLTP", "DW")
    ,@("OLTP", "SSAS")
    ,@("DW", "SSAS")
)

foreach ($Cache in @("Warm", "Cold")) {

    foreach ($Pair in $Pairs) {

        $Baseline = $Statistics |
            Where-Object {
                $_.Engine -eq $Pair[0] -and $_.Cache -eq $Cache
            }

        $Target = $Statistics |
            Where-Object {
                $_.Engine -eq $Pair[1] -and $_.Cache -eq $Cache
            }

        $Speedup = $Baseline.Mean_ms / $Target.Mean_ms

        $Difference = $Baseline.Mean_ms - $Target.Mean_ms

        $Gain = ($Difference / $Baseline.Mean_ms) * 100

        $Comparisons += [PSCustomObject]@{
            Experiment    = "E02_Dice"
            Volume        = $Volume
            Cache         = $Cache
            Baseline      = $Pair[0]
            Target        = $Pair[1]
            Baseline_ms   = $Baseline.Mean_ms
            Target_ms     = $Target.Mean_ms
            Difference_ms = $Difference
            Speedup       = $Speedup
            Gain_pct      = $Gain
        }
    }
}

# 15. Influence du cache

$CacheEffects = @()

foreach ($Engine in $Engines) {

    $Warm = $Statistics |
        Where-Object {
            $_.Engine -eq $Engine -and $_.Cache -eq "Warm"
        }

    $Cold = $Statistics |
        Where-Object {
            $_.Engine -eq $Engine -and $_.Cache -eq "Cold"
        }

    $CacheGain = (($Cold.Mean_ms - $Warm.Mean_ms) / $Cold.Mean_ms) * 100

    $CacheEffects += [PSCustomObject]@{
        Engine         = $Engine
        Volume         = $Volume
        Warm_Mean_ms   = $Warm.Mean_ms
        Cold_Mean_ms   = $Cold.Mean_ms
        Cache_Gain_pct = $CacheGain
    }
}

# 16. Export CSV

$Timestamp = Get-Date -Format "yyyyMMdd_HHmmss"

$RawFile = Join-Path $OutputDir "E02_100K_Three_Engines_Raw_$Timestamp.csv"

$StatsFile = Join-Path $OutputDir "E02_100K_Three_Engines_Statistics_$Timestamp.csv"

$ComparisonFile = Join-Path $OutputDir "E02_100K_Three_Engines_Comparison_$Timestamp.csv"

$CacheFile = Join-Path $OutputDir "E02_100K_Three_Engines_CacheEffects_$Timestamp.csv"

$Results |
    Export-Csv -Path $RawFile -NoTypeInformation -Encoding UTF8

$Statistics |
    Export-Csv -Path $StatsFile -NoTypeInformation -Encoding UTF8

$Comparisons |
    Export-Csv -Path $ComparisonFile -NoTypeInformation -Encoding UTF8

$CacheEffects |
    Export-Csv -Path $CacheFile -NoTypeInformation -Encoding UTF8

# 17. Affichage des resultats

Write-Host "`n===== STATISTIQUES =====" -ForegroundColor Cyan

$Statistics | Format-List

Write-Host "`n===== COMPARAISONS =====" -ForegroundColor Cyan

$Comparisons | Format-List

Write-Host "`n===== INFLUENCE DU CACHE =====" -ForegroundColor Cyan

$CacheEffects | Format-List

Write-Host "`n===== VALIDATION =====" -ForegroundColor Green

Write-Host "Nombre total de mesures : $($Results.Count)"

Write-Host "`n===== RESULTATS EXPORTES =====" -ForegroundColor Green

Write-Host $RawFile
Write-Host $StatsFile
Write-Host $ComparisonFile
Write-Host $CacheFile



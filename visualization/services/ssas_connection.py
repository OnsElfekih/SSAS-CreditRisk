
from decimal import Decimal
from pathlib import Path

import clr
import pandas as pd

from config.settings import (
    ADOMD_PATH,
    CONNECTION_STRING,
)

if not Path(ADOMD_PATH).is_file():
    raise FileNotFoundError(
        f"ADOMD.NET introuvable : {ADOMD_PATH}"
    )

clr.AddReference(ADOMD_PATH)

from Microsoft.AnalysisServices.AdomdClient import AdomdConnection
from System import Convert


def convert_value(value):
    """Convert .NET values into Python values."""

    if value is None:
        return None

    if isinstance(value, (str, int, float, bool)):
        return value

    type_name = value.GetType().FullName

    if type_name == "System.Decimal":
        return Decimal(str(Convert.ToString(
            value,
            __import__("System").Globalization.CultureInfo.InvariantCulture
        )))

    if type_name in (
        "System.Int16",
        "System.Int32",
        "System.Int64",
        "System.Byte",
    ):
        return int(value)

    if type_name in ("System.Double", "System.Single"):
        return float(value)

    return str(value)


def test_connection():
    connection = AdomdConnection(CONNECTION_STRING)

    try:
        connection.Open()

        return {
            "status": str(connection.State),
            "version": str(connection.ServerVersion),
        }

    finally:
        connection.Dispose()


def execute_mdx(query):
    """Execute an MDX query and return a DataFrame."""

    connection = AdomdConnection(CONNECTION_STRING)

    try:
        connection.Open()

        command = connection.CreateCommand()

        try:
            command.CommandText = query
            command.CommandTimeout = 60

            reader = command.ExecuteReader()

            try:
                columns = [
                    reader.GetName(i)
                    for i in range(reader.FieldCount)
                ]

                rows = []

                while reader.Read():
                    row = [
                        None if reader.IsDBNull(i)
                        else convert_value(reader.GetValue(i))
                        for i in range(reader.FieldCount)
                    ]

                    rows.append(row)

                return pd.DataFrame(rows, columns=columns)

            finally:
                reader.Dispose()

        finally:
            command.Dispose()

    finally:
        connection.Dispose()

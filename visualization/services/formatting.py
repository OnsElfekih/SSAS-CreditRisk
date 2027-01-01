
def format_number(value, decimals=0):
    """Formater un nombre selon la notation française."""

    return (
        f"{value:,.{decimals}f}"
        .replace(",", " ")
        .replace(".", ",")
    )


def format_percent(value, decimals=2):
    """Formater un ratio sous forme de pourcentage."""

    return f"{format_number(value * 100, decimals)} %"


def format_amount(value, decimals=2):
    """Formater un montant en Deutsche Mark."""

    return f"{format_number(value, decimals)} DM"

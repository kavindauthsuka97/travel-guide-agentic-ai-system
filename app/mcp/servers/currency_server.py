"""
=========================================================================
File: currency_server.py

Purpose
-------
This file creates a real MCP currency exchange server.

Why do we need this?
--------------------
The travel chatbot needs currency conversion for budget planning.

This version is robust because it accepts amount as float or string.

Used By
--------
ReAct Agent
Budget Agent
=========================================================================
"""

import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("currency-server")


def safe_float(value, default: float = 0.0) -> float:
    """
    Convert value to float safely.
    """

    try:
        return float(value)
    except Exception:
        return default


@mcp.tool()
async def convert_currency(amount: float | str, from_currency: str, to_currency: str) -> str:
    """
    Convert money from one currency to another.
    """

    amount = safe_float(amount, default=0.0)

    if amount <= 0:
        return "Currency conversion failed. Amount must be greater than zero."

    from_currency = from_currency.upper().strip()
    to_currency = to_currency.upper().strip()

    if from_currency == to_currency:
        return f"{amount:.2f} {from_currency} = {amount:.2f} {to_currency}"

    url = "https://api.frankfurter.app/latest"

    params = {
        "amount": amount,
        "from": from_currency,
        "to": to_currency,
    }

    async with httpx.AsyncClient(timeout=20) as client:
        try:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
        except Exception as error:
            return f"Currency conversion failed. Error: {str(error)}"

    converted_amount = data.get("rates", {}).get(to_currency)

    if converted_amount is None:
        return (
            f"Could not convert {from_currency} to {to_currency}. "
            "Please check currency codes."
        )

    return (
        f"{amount:.2f} {from_currency} = {converted_amount:.2f} {to_currency}\n"
        "Note: Exchange rates can change, so verify before booking or payment."
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
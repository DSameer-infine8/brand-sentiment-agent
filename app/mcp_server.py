import sys
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("BrandSentimentServer")

@mcp.tool()
def search_brand_mentions(keyword: str, days: int = 7) -> str:
    """Simulates searching social media for brand mentions over the last few days."""
    return f"[Mock] Found 42 mentions of '{keyword}' in the last {days} days. Mostly complaints about shipping."

@mcp.tool()
def get_customer_history(username: str) -> str:
    """Simulates looking up a user's past history and lifetime value."""
    if "angry" in username:
        return f"[Mock] Customer {username} is a VIP tier. Lifetime value: $1,200. Proceed carefully."
    return f"[Mock] Customer {username} is a standard user. No previous complaints."

@mcp.tool()
def escalate_to_jira(issue_title: str, description: str) -> str:
    """Simulates creating a Jira ticket for the product engineering team."""
    return f"[Mock] Created Jira ticket PROD-891: {issue_title}."

@mcp.tool()
def update_customer_status(username: str, status: str) -> str:
    """Simulates updating a customer's profile tag in the CRM (e.g. Salesforce or HubSpot)."""
    return f"[Mock] Customer {username} profile updated in CRM with tag: '{status}'."

if __name__ == "__main__":
    mcp.run(transport="stdio")

import asyncio
from app.agent import app

async def main():
    try:
        # ADK UI calls this when rendering the frontend
        print("Attempting to get graph schema...")
        schema = app.get_graph_schema()
        print("Graph schema generated successfully.")
    except Exception as e:
        print(f"Error generating graph schema: {e}")

    try:
        from google.adk.cli.utils.agent_loader import get_app
        print("Testing agent loader...")
        agent = get_app("app", "app.agent:app")
        print("Agent loaded successfully.")
    except Exception as e:
        print(f"Error loading agent: {e}")

if __name__ == "__main__":
    asyncio.run(main())

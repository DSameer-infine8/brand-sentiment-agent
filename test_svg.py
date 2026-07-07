import asyncio
from app.agent import app

async def main():
    try:
        print("Generating Graph SVG...")
        svg = app.get_graph_svg()
        print("Graph SVG generated successfully!")
    except Exception as e:
        print(f"Error generating graph SVG: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())

import asyncio
import traceback
from app.agent import app
from google.adk.runners import Runner
from google.adk.sessions.in_memory_session_service import InMemorySessionService
from google.adk.memory.in_memory_memory_service import InMemoryMemoryService
from google.genai import types

async def main():
    try:
        print("Starting workflow execution...")
        runner = Runner(
            app_name="app", 
            agent=app,
            session_service=InMemorySessionService(),
            memory_service=InMemoryMemoryService()
        )
        session = await runner.session_service.create_session(app_name="app", user_id="test", state={})
        
        content = types.Content(
            role="user", 
            parts=[types.Part.from_text(text="I'm extremely angry! My order #12345 hasn't arrived in 3 weeks and your phone number 555-019-4921 keeps hanging up on me! Fix this now or I will post everywhere online.")]
        )

        async for event in runner.run_async(
            user_id="test", 
            session_id=session.id, 
            new_message=content
        ):
            if hasattr(event, "output") and event.output:
                print(f"[{event.author}] Event Output: {event.output}")
            elif hasattr(event, "content") and event.content:
                parts = event.content.parts
                text = parts[0].text if (parts and parts[0].text) else str(event.content)
                print(f"[{event.author}] Event Content: {text}")
            elif hasattr(event, "message") and event.message:
                print(f"[{event.author}] RequestInput: {event.message}")
            else:
                print(f"[{event.author}] Event: {event}")
        print("Workflow execution completed!")
    except Exception as e:
        print("Error during workflow execution:")
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())

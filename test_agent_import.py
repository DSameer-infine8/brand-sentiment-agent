import sys
import traceback

try:
    print("Trying to import app.agent...")
    import app.agent
    print("Import successful!")
except Exception as e:
    print("Import failed!")
    traceback.print_exc()

import sys
import traceback

try:
    from app.agent import app
    print("Graph built successfully.")
    
    app.validate_graph()
    print("Graph validated successfully.")
    
except Exception as e:
    print("Error during build/validation:")
    traceback.print_exc()

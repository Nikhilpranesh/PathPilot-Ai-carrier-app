"""
Simple run script for the PathPilot application.
"""
import sys
from pathlib import Path

# Add parent directory to path for src package
sys.path.insert(0, str(Path(__file__).parent))

# Now import and run the app
from src.app import create_app

if __name__ == '__main__':
    app = create_app()
    print("🚀 Starting PathPilot...")
    print("📍 Server running at: http://127.0.0.1:5008")
    print("Press Ctrl+C to stop")
    app.run(debug=True, host='0.0.0.0', port=5008)
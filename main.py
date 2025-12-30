import sys
import os
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="YouTube API Wrapper")
    parser.add_argument("--server", action="store_true", help="Start the API server")
    parser.add_argument("--host", default="0.0.0.0", help="Server host")
    parser.add_argument("--port", type=int, default=8000, help="Server port")
    parser.add_argument("--debug", action="store_true", help="Enable debug mode")
    
    args = parser.parse_args()
    
    if args.server:
        print("🚀 Starting YouTube API Wrapper...")
        print(f"📁 Project root: {project_root}")
        
        # Clear any cache
        import shutil
        for cache_dir in ["__pycache__", "server/__pycache__", "core/__pycache__", "endpoints/__pycache__"]:
            cache_path = project_root / cache_dir
            if cache_path.exists():
                shutil.rmtree(cache_path)
        
        print(f"🌐 Server: http://{args.host}:{args.port}")
        print(f"🔧 Debug mode: {args.debug}")
        print("📖 Documentation: http://localhost:8000/docs")
        print("🔄 Press Ctrl+C to stop the server")
        print("-" * 50)
        
        # FIX: Pass app as string when using reload
        import uvicorn
        
        if args.debug:
            # When debug/reload is True, pass as string
            uvicorn.run(
                "server.app:app",
                host=args.host,
                port=args.port,
                reload=True
            )
        else:
            # When no reload needed, you can pass the object directly
            from server.app import app
            uvicorn.run(
                app,
                host=args.host,
                port=args.port,
                reload=False
            )
    else:
        parser.print_help()
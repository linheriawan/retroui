"""
RetroShell command line interface
"""
import sys
import os

def main():
    """Main entry point for retroshell-demo command"""
    # Add current directory to path so we can import example
    current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sys.path.insert(0, current_dir)
    
    try:
        # Import and run the example
        from example import main as demo_main
        demo_main()
    except ImportError:
        print("❌ Could not find example.py")
        print("Please run 'python example.py' from the RetroShell directory.")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error running demo: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
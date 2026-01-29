#!/usr/bin/env python3
"""
Expense Tracker Application Launcher
Choose between Tkinter GUI or Streamlit Web Interface
"""

import sys
import subprocess
import os

def run_tkinter_app():
    """Run the Tkinter GUI application"""
    try:
        print("Starting Tkinter GUI application...")
        from expense_tracker_gui import main
        main()
    except ImportError as e:
        print(f"Error importing Tkinter app: {e}")
        print("Make sure all dependencies are installed: pip install -r requirements.txt")
    except Exception as e:
        print(f"Error running Tkinter app: {e}")

def run_streamlit_app():
    """Run the Streamlit web application"""
    try:
        print("Starting Streamlit web application...")
        print("The app will open in your default web browser.")
        print("Press Ctrl+C to stop the server.")
        
        # Run streamlit
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", 
            "expense_tracker_web.py",
            "--server.port", "8501",
            "--server.address", "localhost"
        ])
    except KeyboardInterrupt:
        print("\nStreamlit app stopped.")
    except Exception as e:
        print(f"Error running Streamlit app: {e}")
        print("Make sure Streamlit is installed: pip install streamlit")

def main():
    """Main launcher function"""
    print("=" * 50)
    print("💰 Personal Expense Tracker")
    print("=" * 50)
    print()
    print("Choose your preferred interface:")
    print("1. Tkinter GUI (Desktop Application)")
    print("2. Streamlit Web Interface (Browser)")
    print("3. Exit")
    print()
    
    while True:
        try:
            choice = input("Enter your choice (1-3): ").strip()
            
            if choice == "1":
                run_tkinter_app()
                break
            elif choice == "2":
                run_streamlit_app()
                break
            elif choice == "3":
                print("Goodbye!")
                break
            else:
                print("Invalid choice. Please enter 1, 2, or 3.")
                
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    main()

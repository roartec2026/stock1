#!/usr/bin/env python
"""
Universal Runner Script
Automatically sets up virtual environment, installs dependencies, and runs the application.
"""

import os
import sys
import subprocess
import platform

def run_command(command, shell=False):
    """Execute a command and handle errors."""
    try:
        if shell:
            result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        else:
            result = subprocess.run(command, check=True, capture_output=True, text=True)
        if result.stdout:
            print(result.stdout)
        return True
    except FileNotFoundError as e:
        print(f"Error: File not found - {e}")
        print(f"Command: {' '.join(command) if isinstance(command, list) else command}")
        return False
    except subprocess.CalledProcessError as e:
        print(f"Error executing command: {' '.join(command) if isinstance(command, list) else command}")
        print(f"Error output: {e.stderr}")
        return False

def main():
    print("=" * 60)
    print("🏛️  Data Processing Portal - Automated Setup")
    print("   NSE Stock Analysis – Government Standard Interface")
    print("=" * 60)
    
    # Determine virtual environment directory
    venv_dir = ".venv"
    is_windows = platform.system() == "Windows"
    
    # Step 1: Create virtual environment if it doesn't exist
    if not os.path.exists(venv_dir):
        print("\n[1/3] Creating virtual environment...")
        if not run_command([sys.executable, "-m", "venv", venv_dir]):
            print("Failed to create virtual environment.")
            return 1
    else:
        print("\n[1/3] Virtual environment already exists.")
    
    # Step 2: Determine activation script path
    if is_windows:
        activate_script = os.path.join(venv_dir, "Scripts", "activate.bat")
        pip_path = os.path.join(venv_dir, "Scripts", "pip.exe")
        python_path = os.path.join(venv_dir, "Scripts", "python.exe")
    else:
        activate_script = os.path.join(venv_dir, "bin", "activate")
        pip_path = os.path.join(venv_dir, "bin", "pip")
        python_path = os.path.join(venv_dir, "bin", "python")
    
    # Step 3: Install requirements
    print("\n[2/3] Installing requirements...")
    if not os.path.exists("requirements.txt"):
        print("Warning: requirements.txt not found. Skipping package installation.")
    else:
        # Use python -m pip instead of pip directly for better compatibility
        if not os.path.exists(pip_path):
            # If pip.exe doesn't exist, use python -m pip
            if not run_command([python_path, "-m", "pip", "install", "-r", "requirements.txt"]):
                print("Failed to install requirements.")
                return 1
        else:
            if not run_command([pip_path, "install", "-r", "requirements.txt"]):
                print("Failed to install requirements.")
                return 1
    
    # Step 4: Run the main application
    print("\n[3/3] Starting application...")
    print("=" * 60)
    print("🚀 Application will open in your default browser.")
    print("   Press Ctrl+C to stop the application.")
    print("=" * 60)
    
    streamlit_path = os.path.join(venv_dir, "Scripts", "streamlit.exe") if is_windows else os.path.join(venv_dir, "bin", "streamlit")
    
    # Run streamlit
    try:
        subprocess.run([streamlit_path, "run", "app22.py"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Failed to start application: {e}")
        return 1
    except KeyboardInterrupt:
        print("\n\nApplication stopped by user.")
        return 0
    
    return 0

if __name__ == "__main__":
    sys.exit(main())


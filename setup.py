#!/usr/bin/env python3
"""
Setup script for VBC Document Processor
"""

import os
import subprocess
import sys

def run_command(command, cwd=None):
    """Run a command and return the result"""
    try:
        result = subprocess.run(command, shell=True, cwd=cwd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"Error running command: {command}")
            print(f"Error: {result.stderr}")
            return False
        return True
    except Exception as e:
        print(f"Exception running command {command}: {e}")
        return False

def setup_backend():
    """Setup backend dependencies"""
    print("Setting up backend...")
    backend_dir = os.path.join(os.getcwd(), "backend")
    
    if not run_command("pip install -r requirements.txt", cwd=backend_dir):
        print("Failed to install backend dependencies")
        return False
    
    print("Backend setup completed!")
    return True

def setup_frontend():
    """Setup frontend dependencies"""
    print("Setting up frontend...")
    frontend_dir = os.path.join(os.getcwd(), "frontend")
    
    if not run_command("npm install", cwd=frontend_dir):
        print("Failed to install frontend dependencies")
        return False
    
    print("Frontend setup completed!")
    return True

def check_requirements():
    """Check if required tools are installed"""
    print("Checking requirements...")
    
    # Check Python
    try:
        import sys
        if sys.version_info < (3, 8):
            print("Python 3.8 or higher is required")
            return False
        print(f"✓ Python {sys.version}")
    except:
        print("✗ Python not found")
        return False
    
    # Check Node.js
    if not run_command("node --version"):
        print("✗ Node.js not found. Please install Node.js 16 or higher")
        return False
    print("✓ Node.js found")
    
    # Check npm
    if not run_command("npm --version"):
        print("✗ npm not found")
        return False
    print("✓ npm found")
    
    # Check Docker (optional)
    if run_command("docker --version"):
        print("✓ Docker found")
    else:
        print("⚠ Docker not found (optional for containerized deployment)")
    
    return True

def main():
    """Main setup function"""
    print("VBC Document Processor Setup")
    print("=" * 40)
    
    if not check_requirements():
        print("Requirements check failed. Please install missing dependencies.")
        sys.exit(1)
    
    # Check if .env file exists
    if not os.path.exists(".env"):
        print("⚠ .env file not found. Please copy .env.example to .env and configure your settings.")
        print("Most importantly, add your OpenAI API key to the OPENAI_API_KEY variable.")
    
    # Setup backend
    if not setup_backend():
        print("Backend setup failed")
        sys.exit(1)
    
    # Setup frontend
    if not setup_frontend():
        print("Frontend setup failed")
        sys.exit(1)
    
    print("\n" + "=" * 40)
    print("Setup completed successfully!")
    print("\nNext steps:")
    print("1. Configure your .env file with your OpenAI API key")
    print("2. Run with Docker: docker-compose up --build")
    print("3. Or run manually:")
    print("   - Backend: cd backend && uvicorn app.main:app --reload")
    print("   - Frontend: cd frontend && npm start")
    print("\nAccess the application at: http://localhost:3000")
    print("API documentation at: http://localhost:8000/docs")

if __name__ == "__main__":
    main()

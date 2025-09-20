#!/usr/bin/env python3
"""
Complete System Startup Script
This script starts both the FastAPI server and Celery worker
"""

import subprocess
import sys
import time
import os
from multiprocessing import Process

def start_redis():
    """Start Redis server (if not already running)"""
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        r.ping()
        print("✅ Redis is already running")
    except:
        print("❌ Redis is not running. Please start Redis first:")
        print("   Windows: Download Redis from https://github.com/microsoftarchive/redis/releases")
        print("   Linux/Mac: sudo systemctl start redis")
        return False
    return True

def start_celery_worker():
    """Start Celery worker"""
    print("🚀 Starting Celery worker...")
    subprocess.run([sys.executable, "start_worker.py"])

def start_fastapi():
    """Start FastAPI server"""
    print("🚀 Starting FastAPI server...")
    subprocess.run([sys.executable, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"])

if __name__ == "__main__":
    print("🎯 Financial Document Analyzer - Complete System Startup")
    print("=" * 60)
    
    # Check Redis
    if not start_redis():
        sys.exit(1)
    
    print("\n📋 Starting services...")
    print("1. FastAPI Server: http://localhost:8000")
    print("2. Celery Worker: Processing queue")
    print("3. Interactive Docs: http://localhost:8000/docs")
    print("\nPress Ctrl+C to stop all services")
    
    try:
        # Start Celery worker in a separate process
        worker_process = Process(target=start_celery_worker)
        worker_process.start()
        
        # Give worker time to start
        time.sleep(2)
        
        # Start FastAPI server (this will block)
        start_fastapi()
        
    except KeyboardInterrupt:
        print("\n🛑 Shutting down services...")
        worker_process.terminate()
        worker_process.join()
        print("✅ All services stopped")

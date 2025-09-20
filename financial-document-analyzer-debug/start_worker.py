#!/usr/bin/env python3
"""
Celery Worker Startup Script
Run this to start the Celery worker for processing financial documents
"""

from celery_app import celery_app

if __name__ == "__main__":
    # Start the Celery worker
    celery_app.worker_main([
        'worker',
        '--loglevel=info',
        '--concurrency=2',  # Adjust based on your system
        '--queues=financial_analyzer'
    ])

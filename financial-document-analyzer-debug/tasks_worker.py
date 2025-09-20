from celery_app import celery_app
from models import AnalysisResult, SessionLocal
from main import run_crew
import time
import uuid
from datetime import datetime

@celery_app.task(bind=True)
def process_financial_document(self, task_id: str, file_path: str, query: str):
    """
    Process financial document analysis task
    """
    db = SessionLocal()
    try:
        # Update task status to processing
        analysis = db.query(AnalysisResult).filter(AnalysisResult.task_id == task_id).first()
        if analysis:
            analysis.status = "processing"
            analysis.created_at = datetime.utcnow()
            db.commit()
        
        # Process the document
        start_time = time.time()
        result = run_crew(query=query, file_path=file_path)
        processing_time = time.time() - start_time
        
        # Update task with results
        if analysis:
            analysis.status = "completed"
            analysis.result = str(result)
            analysis.completed_at = datetime.utcnow()
            analysis.processing_time = processing_time
            db.commit()
        
        return {
            "task_id": task_id,
            "status": "completed",
            "result": str(result),
            "processing_time": processing_time
        }
        
    except Exception as e:
        # Update task with error
        if analysis:
            analysis.status = "failed"
            analysis.error_message = str(e)
            analysis.completed_at = datetime.utcnow()
            db.commit()
        
        # Retry the task if it's a temporary error
        if self.request.retries < 3:
            raise self.retry(countdown=60, exc=e)
        
        return {
            "task_id": task_id,
            "status": "failed",
            "error": str(e)
        }
    finally:
        db.close()

@celery_app.task
def cleanup_old_tasks():
    """
    Cleanup old completed tasks (older than 7 days)
    """
    db = SessionLocal()
    try:
        from datetime import datetime, timedelta
        cutoff_date = datetime.utcnow() - timedelta(days=7)
        
        old_tasks = db.query(AnalysisResult).filter(
            AnalysisResult.status.in_(["completed", "failed"]),
            AnalysisResult.completed_at < cutoff_date
        ).all()
        
        for task in old_tasks:
            db.delete(task)
        
        db.commit()
        return f"Cleaned up {len(old_tasks)} old tasks"
    except Exception as e:
        return f"Error cleaning up tasks: {str(e)}"
    finally:
        db.close()

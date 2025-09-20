from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Depends, BackgroundTasks
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import os
import uuid
import asyncio
from datetime import datetime
from typing import Optional

from crewai import Crew, Process
from agents import financial_analyst, verifier, investment_advisor, risk_assessor
from task import analyze_financial_document, investment_analysis, risk_assessment, verification
from models import AnalysisResult, User, AnalysisMetrics, get_db, create_tables
from tasks_worker import process_financial_document

app = FastAPI(title="Financial Document Analyzer with Queue & Database")

# Create database tables on startup
@app.on_event("startup")
async def startup_event():
    create_tables()

def run_crew(query: str, file_path: str="data/sample.pdf"):
    """To run the whole crew"""
    financial_crew = Crew(
        agents=[financial_analyst, verifier, investment_advisor, risk_assessor],
        tasks=[verification, analyze_financial_document, investment_analysis, risk_assessment],
        process=Process.sequential,
        verbose=True
    )
    
    result = financial_crew.kickoff(inputs={'query': query, 'file_path': file_path})
    return result

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Financial Document Analyzer API is running"}

@app.post("/analyze")
async def analyze_financial_document_endpoint(
    file: UploadFile = File(...),
    query: str = Form(default="Analyze this financial document for investment insights"),
    db: Session = Depends(get_db)
):
    """Analyze financial document and provide comprehensive investment recommendations using queue system"""
    
    task_id = str(uuid.uuid4())
    file_id = str(uuid.uuid4())
    file_path = f"data/financial_document_{file_id}.pdf"
    
    try:
        # Ensure data directory exists
        os.makedirs("data", exist_ok=True)
        
        # Validate file type
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="Only PDF files are supported")
        
        # Save uploaded file
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Validate query
        if not query or query.strip() == "":
            query = "Analyze this financial document for investment insights"
        
        # Create database record
        analysis_record = AnalysisResult(
            task_id=task_id,
            file_name=file.filename,
            file_path=file_path,
            query=query.strip(),
            status="pending"
        )
        db.add(analysis_record)
        db.commit()
        
        # Queue the task for processing
        task = process_financial_document.delay(task_id, file_path, query.strip())
        
        return {
            "status": "queued",
            "task_id": task_id,
            "message": "Document queued for analysis. Use the task_id to check status.",
            "query": query,
            "file_processed": file.filename
        }
        
    except HTTPException:
        raise
    except Exception as e:
        # Clean up file if error occurs
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except Exception:
                pass
        raise HTTPException(status_code=500, detail=f"Error processing financial document: {str(e)}")

@app.get("/task/{task_id}")
async def get_task_status(task_id: str, db: Session = Depends(get_db)):
    """Get the status and result of a specific task"""
    analysis = db.query(AnalysisResult).filter(AnalysisResult.task_id == task_id).first()
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return {
        "task_id": task_id,
        "status": analysis.status,
        "file_name": analysis.file_name,
        "query": analysis.query,
        "created_at": analysis.created_at,
        "completed_at": analysis.completed_at,
        "processing_time": analysis.processing_time,
        "result": analysis.result if analysis.status == "completed" else None,
        "error_message": analysis.error_message if analysis.status == "failed" else None
    }

@app.get("/tasks")
async def list_tasks(
    status: Optional[str] = None,
    limit: int = 10,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """List all analysis tasks with optional filtering"""
    query = db.query(AnalysisResult)
    
    if status:
        query = query.filter(AnalysisResult.status == status)
    
    tasks = query.order_by(AnalysisResult.created_at.desc()).offset(offset).limit(limit).all()
    
    return {
        "tasks": [
            {
                "task_id": task.task_id,
                "status": task.status,
                "file_name": task.file_name,
                "query": task.query,
                "created_at": task.created_at,
                "completed_at": task.completed_at,
                "processing_time": task.processing_time
            }
            for task in tasks
        ],
        "total": query.count(),
        "limit": limit,
        "offset": offset
    }

@app.delete("/task/{task_id}")
async def delete_task(task_id: str, db: Session = Depends(get_db)):
    """Delete a specific task and its associated file"""
    analysis = db.query(AnalysisResult).filter(AnalysisResult.task_id == task_id).first()
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Delete associated file
    if os.path.exists(analysis.file_path):
        try:
            os.remove(analysis.file_path)
        except Exception:
            pass
    
    # Delete database record
    db.delete(analysis)
    db.commit()
    
    return {"message": "Task deleted successfully"}

@app.get("/stats")
async def get_stats(db: Session = Depends(get_db)):
    """Get system statistics"""
    total_tasks = db.query(AnalysisResult).count()
    completed_tasks = db.query(AnalysisResult).filter(AnalysisResult.status == "completed").count()
    pending_tasks = db.query(AnalysisResult).filter(AnalysisResult.status == "pending").count()
    processing_tasks = db.query(AnalysisResult).filter(AnalysisResult.status == "processing").count()
    failed_tasks = db.query(AnalysisResult).filter(AnalysisResult.status == "failed").count()
    
    # Calculate average processing time
    avg_processing_time = db.query(AnalysisResult).filter(
        AnalysisResult.processing_time.isnot(None)
    ).with_entities(
        db.func.avg(AnalysisResult.processing_time)
    ).scalar() or 0
    
    return {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
        "processing_tasks": processing_tasks,
        "failed_tasks": failed_tasks,
        "average_processing_time": round(avg_processing_time, 2) if avg_processing_time else 0
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

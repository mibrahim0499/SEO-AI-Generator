"""Database setup and operations."""
import sqlite3
import json
from typing import Optional, Dict, Any
from datetime import datetime
from pathlib import Path
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class Database:
    """Database manager for job persistence."""
    
    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or settings.database_path
        # Ensure data directory exists
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_database()
    
    def _init_database(self):
        """Initialize database schema."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                job_id TEXT PRIMARY KEY,
                status TEXT NOT NULL,
                request_data TEXT NOT NULL,
                result_data TEXT,
                error_message TEXT,
                created_at TEXT NOT NULL,
                completed_at TEXT,
                updated_at TEXT NOT NULL,
                intermediate_state TEXT,
                current_step TEXT
            )
        """)
        
        # Add new columns if they don't exist (migration for existing databases)
        try:
            cursor.execute("ALTER TABLE jobs ADD COLUMN intermediate_state TEXT")
        except sqlite3.OperationalError:
            pass  # Column already exists
        
        try:
            cursor.execute("ALTER TABLE jobs ADD COLUMN current_step TEXT")
        except sqlite3.OperationalError:
            pass  # Column already exists
        
        conn.commit()
        conn.close()
    
    def create_job(
        self,
        job_id: str,
        request_data: Dict[str, Any]
    ) -> None:
        """Create a new job record."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        now = datetime.utcnow().isoformat()
        cursor.execute("""
            INSERT INTO jobs (job_id, status, request_data, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            job_id,
            "pending",
            json.dumps(request_data),
            now,
            now
        ))
        
        conn.commit()
        conn.close()
    
    def update_job_status(
        self,
        job_id: str,
        status: str,
        result_data: Optional[Dict[str, Any]] = None,
        error_message: Optional[str] = None
    ) -> None:
        """Update job status and optionally result data."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        now = datetime.utcnow().isoformat()
        completed_at = now if status in ["completed", "failed"] else None
        
        if result_data:
            cursor.execute("""
                UPDATE jobs
                SET status = ?, result_data = ?, error_message = ?, 
                    completed_at = ?, updated_at = ?
                WHERE job_id = ?
            """, (
                status,
                json.dumps(result_data),
                error_message,
                completed_at,
                now,
                job_id
            ))
        else:
            cursor.execute("""
                UPDATE jobs
                SET status = ?, error_message = ?, completed_at = ?, updated_at = ?
                WHERE job_id = ?
            """, (
                status,
                error_message,
                completed_at,
                now,
                job_id
            ))
        
        conn.commit()
        conn.close()
    
    def save_intermediate_state(
        self,
        job_id: str,
        current_step: str,
        intermediate_state: Dict[str, Any]
    ) -> None:
        """Save intermediate state for job resumability."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        now = datetime.utcnow().isoformat()
        cursor.execute("""
            UPDATE jobs
            SET intermediate_state = ?, current_step = ?, updated_at = ?
            WHERE job_id = ?
        """, (
            json.dumps(intermediate_state),
            current_step,
            now,
            job_id
        ))
        
        conn.commit()
        conn.close()
        logger.debug(f"Saved intermediate state for job {job_id} at step {current_step}")
    
    def get_intermediate_state(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get intermediate state for a job."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT intermediate_state, current_step
            FROM jobs
            WHERE job_id = ?
        """, (job_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row or not row["intermediate_state"]:
            return None
        
        try:
            state = json.loads(row["intermediate_state"])
            state["current_step"] = row["current_step"]
            return state
        except (json.JSONDecodeError, TypeError):
            logger.error(f"Failed to parse intermediate state for job {job_id}")
            return None
    
    def get_job(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get job by ID."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM jobs WHERE job_id = ?", (job_id,))
        row = cursor.fetchone()
        
        conn.close()
        
        if not row:
            return None
        
        job_data = dict(row)
        # Parse JSON fields
        if job_data.get("request_data"):
            job_data["request_data"] = json.loads(job_data["request_data"])
        if job_data.get("result_data"):
            job_data["result_data"] = json.loads(job_data["result_data"])
        if job_data.get("intermediate_state"):
            try:
                job_data["intermediate_state"] = json.loads(job_data["intermediate_state"])
            except (json.JSONDecodeError, TypeError):
                job_data["intermediate_state"] = None
        
        return job_data
    
    def list_jobs(self, limit: int = 100) -> list:
        """List recent jobs."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM jobs
            ORDER BY created_at DESC
            LIMIT ?
        """, (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        jobs = []
        for row in rows:
            job_data = dict(row)
            if job_data.get("request_data"):
                job_data["request_data"] = json.loads(job_data["request_data"])
            if job_data.get("result_data"):
                job_data["result_data"] = json.loads(job_data["result_data"])
            if job_data.get("intermediate_state"):
                try:
                    job_data["intermediate_state"] = json.loads(job_data["intermediate_state"])
                except (json.JSONDecodeError, TypeError):
                    job_data["intermediate_state"] = None
            jobs.append(job_data)
        
        return jobs
    
    def get_running_jobs(self) -> list:
        """Get all jobs with status 'running' (for auto-resume on server start)."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT job_id, intermediate_state, current_step
            FROM jobs
            WHERE status = 'running'
        """)
        
        rows = cursor.fetchall()
        conn.close()
        
        jobs = []
        for row in rows:
            job_data = {
                "job_id": row["job_id"],
                "current_step": row["current_step"]
            }
            if row["intermediate_state"]:
                try:
                    job_data["intermediate_state"] = json.loads(row["intermediate_state"])
                except (json.JSONDecodeError, TypeError):
                    job_data["intermediate_state"] = None
            else:
                job_data["intermediate_state"] = None
            jobs.append(job_data)
        
        return jobs


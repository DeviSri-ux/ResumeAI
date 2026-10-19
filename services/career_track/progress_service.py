"""
Progress Tracking Service for ResumeAI Career Track.
Tracks learning topics, practice attempts, projects completed, and roadmap stages.
Computes completion metrics deterministically.
"""

from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from services.career_track.models import UserProgress
from database.career_db import save_user_progress, get_user_progress


class ProgressService:
    """
    Manages candidate progression milestones deterministically.
    """

    @staticmethod
    def get_or_create_progress(submission_id: str) -> UserProgress:
        """Fetch existing progress or initialize new progress state."""
        existing = get_user_progress(submission_id)
        if existing:
            return existing

        now_iso = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')
        initial_progress = UserProgress(
            submission_id=submission_id,
            current_stage=1,
            completed_stages=[],
            completed_topics=[],
            completed_practices=[],
            completed_projects=[],
            overall_completion_rate=0.0,
            last_active_at=now_iso
        )
        save_user_progress(initial_progress)
        return initial_progress

    @staticmethod
    def record_stage_completed(submission_id: str, stage_number: int) -> UserProgress:
        """Mark a roadmap stage completed and compute updated rate."""
        progress = ProgressService.get_or_create_progress(submission_id)
        if stage_number not in progress.completed_stages:
            progress.completed_stages.append(stage_number)
            progress.completed_stages.sort()

        # Update current stage to next
        next_stage = max(progress.completed_stages) + 1 if progress.completed_stages else 1
        progress.current_stage = min(next_stage, 7)

        # 7 total stages in benchmark roadmap
        progress.overall_completion_rate = round((len(progress.completed_stages) / 7.0) * 100.0, 1)
        progress.last_active_at = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')

        save_user_progress(progress)
        return progress

    @staticmethod
    def record_topic_completed(submission_id: str, topic_name: str) -> UserProgress:
        """Record completion of a study center learning topic."""
        progress = ProgressService.get_or_create_progress(submission_id)
        if topic_name not in progress.completed_topics:
            progress.completed_topics.append(topic_name)
        progress.last_active_at = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')
        save_user_progress(progress)
        return progress

    @staticmethod
    def record_practice_completed(submission_id: str, practice_id: str) -> UserProgress:
        """Record completion of a practice question."""
        progress = ProgressService.get_or_create_progress(submission_id)
        if practice_id not in progress.completed_practices:
            progress.completed_practices.append(practice_id)
        progress.last_active_at = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')
        save_user_progress(progress)
        return progress

    @staticmethod
    def record_project_completed(submission_id: str, project_name: str) -> UserProgress:
        """Record completion of a capstone or mini project."""
        progress = ProgressService.get_or_create_progress(submission_id)
        if project_name not in progress.completed_projects:
            progress.completed_projects.append(project_name)
        progress.last_active_at = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')
        save_user_progress(progress)
        return progress

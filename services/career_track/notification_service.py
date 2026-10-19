"""
Notification Service for ResumeAI Career Track.
Generates actionable, non-spam notifications derived strictly from candidate state.
Notification priorities:
- INFO: Informational status updates (e.g. roadmap created)
- ACTION_REQUIRED: Critical skill gaps or immediate improvements
- MILESTONE: Achievements (e.g. stage or project completion)
- REMINDER: Next recommended step guidance
"""

import uuid
from datetime import datetime, timezone
from typing import List, Optional
from services.career_track.models import NotificationItem, NotificationPriority, SkillGap, PriorityTier
from database.career_db import save_notification, get_notifications, mark_notification_read


class NotificationService:
    """
    Deterministic notification generator and manager.
    """

    @staticmethod
    def generate_initial_notifications(
        submission_id: str,
        target_role: str,
        skill_gaps: List[SkillGap]
    ) -> List[NotificationItem]:
        """
        Create initial set of actionable notifications after intake & analysis.
        """
        now_iso = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')
        notifications: List[NotificationItem] = []

        # 1. Roadmap ready notification
        n1 = NotificationItem(
            id=f"notif-{uuid.uuid4().hex[:10]}",
            submission_id=submission_id,
            title="Your Roadmap is Ready",
            message=f"Your personalized 7-stage roadmap for {target_role} has been generated.",
            reason="Analysis of your resume against role expectations is complete.",
            priority=NotificationPriority.INFO.value,
            action_url=f"/career/roadmap?id={submission_id}",
            read=False,
            created_at=now_iso,
            related_entity="roadmap"
        )
        notifications.append(n1)
        save_notification(n1)

        # 2. High priority skill gaps notification
        do_first_gaps = [g for g in skill_gaps if g.priority_tier == PriorityTier.DO_FIRST.value and g.status != "Demonstrated"]
        if do_first_gaps:
            gap_names = ", ".join(g.skill_name for g in do_first_gaps[:2])
            n2 = NotificationItem(
                id=f"notif-{uuid.uuid4().hex[:10]}",
                submission_id=submission_id,
                title=f"{len(do_first_gaps)} High-Priority Gaps Identified",
                message=f"Prioritize closing gaps in {gap_names} to meet core {target_role} expectations.",
                reason="These technologies are either directly required by the job description or represent core role fundamentals.",
                priority=NotificationPriority.ACTION_REQUIRED.value,
                action_url=f"/career/gaps?id={submission_id}",
                read=False,
                created_at=now_iso,
                related_entity="skill_gaps"
            )
            notifications.append(n2)
            save_notification(n2)

        # 3. Next step reminder
        n3 = NotificationItem(
            id=f"notif-{uuid.uuid4().hex[:10]}",
            submission_id=submission_id,
            title="Next Recommended Step",
            message="Begin Stage 1 to strengthen fundamentals and verify Git version control hygiene.",
            reason="Building clean foundations ensures you can tackle advanced frameworks and capstones smoothly.",
            priority=NotificationPriority.REMINDER.value,
            action_url=f"/career/roadmap?id={submission_id}",
            read=False,
            created_at=now_iso,
            related_entity="roadmap_stage_1"
        )
        notifications.append(n3)
        save_notification(n3)

        return notifications

    @staticmethod
    def get_user_notifications(submission_id: str, unread_only: bool = False) -> List[NotificationItem]:
        """Fetch all notifications for a submission."""
        return get_notifications(submission_id, unread_only=unread_only)

    @staticmethod
    def mark_as_read(notification_id: str) -> None:
        """Mark a notification as read."""
        mark_notification_read(notification_id)

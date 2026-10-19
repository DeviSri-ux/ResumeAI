"""Show how many real roadmap concepts survive catalog resolution."""
import sys
sys.path.insert(0, r'C:\Users\S Devi Sri\New folder (3)\llm')
from database.db import get_db_connection, init_db
from services.career_track.topic_registry import resolve_topic_by_keyword

init_db()
conn = get_db_connection()
conn.row_factory = None

rows = conn.execute(
    '''SELECT submission_id, stage_number, learn_items FROM roadmap_items
       WHERE submission_id IN (
         SELECT submission_id FROM roadmaps ORDER BY updated_at DESC LIMIT 25
       ) ORDER BY submission_id, stage_number''').fetchall()

import json
total = 0
kept = 0
dropped = []
for sid, stage_no, learn in rows:
    for i, text in enumerate(json.loads(learn or '[]')):
        total += 1
        r = resolve_topic_by_keyword(text)
        if r:
            kept += 1
        else:
            dropped.append((stage_no, text))

print(f'concepts in recent roadmaps: {total}')
print(f'resolved via MASTER_TOPICS_CATALOG: {kept}')
print(f'SILENTLY DROPPED: {len(dropped)}  ({100*len(dropped)//max(total,1)}%)')
print('--- sample dropped concepts ---')
for stage_no, text in dropped[:25]:
    print(f'  stage {stage_no}: {text}')
conn.close()
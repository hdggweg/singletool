"""Small, local MRU list, separate from hosts backup preferences."""
import json
import uuid
from pathlib import Path

LIMIT=5

def clean_recent(entries,allowed):
    if not isinstance(entries,list):return []
    result=[]
    for entry in entries:
        if isinstance(entry,str) and entry in allowed and entry not in result:result.append(entry)
    return result[:LIMIT]

def read_recent(path,allowed):
    try:return clean_recent(json.loads(Path(path).read_text(encoding='utf-8')),allowed)
    except (OSError,ValueError):return []

def write_recent(path,entries):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_name('recent-'+uuid.uuid4().hex+'.tmp')
    try:
        temporary.write_text(json.dumps(entries[:LIMIT],ensure_ascii=False),encoding='utf-8')
        temporary.replace(path)
    finally:temporary.unlink(missing_ok=True)

def visit_recent(entries,builder):
    return [builder]+[item for item in entries if item!=builder][:LIMIT-1]

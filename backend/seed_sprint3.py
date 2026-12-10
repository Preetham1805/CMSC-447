"""Reconstruct the previously prepared fictional sample dataset in a LOCAL database.
Existing records are preserved. Running twice is a no-op. Back up before use.
"""
import sqlite3, hashlib, re, argparse
from pathlib import Path
from datetime import datetime

BATCHES = {
    'Food Support': ([4,7,10,13,17,20,25,32], [12,18,23,35,42,50,58,70]),
    'Housing Support': ([6,10,13,17,20,23,27,30], [1,1,1,2,2,2,3,3]),
    'Emergency Aid': ([6,9,12,16,20,24,28,32], [1,1,2,2,2,3,3,4]),
    'Transportation': ([4,8,11,14,18,21,25,30], [3,5,7,9,12,15,18,22]),
    'Hygiene / Supplies': ([5,9,12,16,19,23,27,32], [5,8,13,18,22,26,32,38]),
    'Other': ([5,9,12,16,19,24,28,32], [6,11,16,24,28,31,35,40]),
}
STORIES = [
(5,'Food Support','Groceries during a busy semester','Access to pantry groceries helped me manage my weekly budget and focus on classes.',1),
(7,'Hygiene / Supplies','Access to everyday essentials','Receiving personal care supplies helped me reduce everyday expenses.',1),
(9,'Transportation','Getting to campus','Transportation support helped me attend classes when my usual ride was unavailable.',0),
(11,'Other','Notebooks for the semester','Receiving notebooks and pens helped me keep up with my coursework.',1),
(13,'Housing Support','Finding housing resources','Staff helped me understand available housing resources and identify next steps.',0),
(16,'Emergency Aid','Unexpected expenses','A referral helped me identify support after an unexpected expense.',0),
(18,'Food Support','Food support around exams','Having groceries available helped me concentrate on preparing for exams.',1),
(20,'Hygiene / Supplies','A personal care kit','A personal care kit helped me stretch my budget for the month.',0),
(23,'Transportation','Travel to an interview','Transportation assistance helped me get to an interview on time.',1),
(25,'Other','Preparing for final exams','Extra school supplies helped me organize my study materials.',0),
(28,'Housing Support','Understanding housing options','The information provided helped me explore available housing options.',0),
(32,'Emergency Aid','Support at the right time','The team directed me toward resources that could address my immediate needs.',0),
]
def stamp(day):
    return f'2026-11-{day:02d} 12:00:00.000000' if day <= 30 else '2026-12-01 12:00:00.000000'

def populate(path):
    if not path.is_file(): raise FileNotFoundError(path)
    with sqlite3.connect(path) as c:
        c.execute('PRAGMA foreign_keys=ON')
        backup=path.with_name(path.name+'.backup-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
        with sqlite3.connect(backup) as dest: c.backup(dest)
        c.execute('BEGIN IMMEDIATE')
        for table, fields in {'service_records': {'updated_by':'INTEGER REFERENCES users(id)','updated_at':'DATETIME'}, 'stories':{'rejected':'BOOLEAN NOT NULL DEFAULT 0','reviewed_by':'INTEGER REFERENCES users(id)','reviewed_at':'DATETIME','synthetic':'BOOLEAN NOT NULL DEFAULT 0'}}.items():
            existing={r[1] for r in c.execute(f'PRAGMA table_info({table})')}
            for col, ddl in fields.items():
                if col not in existing: c.execute(f'ALTER TABLE {table} ADD COLUMN {col} {ddl}')
        admin=c.execute("SELECT id FROM users WHERE role='admin' AND is_active=1 LIMIT 1").fetchone()[0]
        staff=c.execute("SELECT id FROM users WHERE role='staff' AND is_active=1 LIMIT 1").fetchone()[0]
        # Recognize the previous bulk script's rows rather than duplicating them.
        count=c.execute("SELECT count(*) FROM service_records WHERE source IN ('sprint3-demo-2026','synthetic-sprint3-2026')").fetchone()[0]
        if count not in (0,48): raise RuntimeError('Partial prior batch found; inspect before reseeding.')
        if not count:
            i=0
            for category,(days,units) in BATCHES.items():
                for day,unit in zip(days,units):
                    digest=hashlib.sha256(f'synthetic-sprint3-demo-2026-student-{i%32:02d}'.encode()).hexdigest(); i+=1
                    c.execute('INSERT INTO service_records(service_type,units,served_at,student_hash,source,created_by,created_at) VALUES (?,?,?,?,?,?,?)',(category,unit,stamp(day),digest,'synthetic-sprint3-2026',staff,stamp(day)))
        c.execute("UPDATE service_records SET source='synthetic-sprint3-2026' WHERE source='sprint3-demo-2026'")
        for day,theme,title,narrative,approved in STORIES:
            old=c.execute('SELECT id FROM stories WHERE title IN (?,?)',(title,'[DEMO S3] '+title)).fetchone()
            if old:
                c.execute('UPDATE stories SET title=?, narrative=CASE WHEN narrative LIKE ? THEN substr(narrative,?) ELSE narrative END, synthetic=1 WHERE id=?',(title,'Synthetic demonstration story: %',len('Synthetic demonstration story: ')+1,old[0]))
            else:
                # Pre-approved seed state is synthetic; do not fabricate reviewer metadata.
                c.execute('INSERT INTO stories(title,theme,narrative,approved,created_by,created_at,synthetic) VALUES (?,?,?,?,?,?,1)',(title,theme,narrative,approved,staff,stamp(day)))
        c.execute("UPDATE stories SET synthetic=1 WHERE title IN ('A small intervention with a big academic impact','Access to basic needs improves academic focus')")
        for sid,title,narrative in c.execute('SELECT id,title,narrative FROM stories WHERE synthetic=1').fetchall():
            clean=lambda t: re.sub(r'\[DEMO(?: S3)?\]\s*','',t,flags=re.I)
            c.execute('UPDATE stories SET title=?,narrative=? WHERE id=?',(clean(title),clean(narrative),sid))
        print('All interactions, units, unique references:',c.execute('SELECT count(*),sum(units),count(distinct student_hash) FROM service_records').fetchone())
        print('Stories, approved:',c.execute('SELECT count(*),sum(approved) FROM stories').fetchone())
        print('Database integrity:',c.execute('PRAGMA integrity_check').fetchone()[0])
    print('Backup:',backup)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--db',type=Path,default=Path(__file__).with_name('retriever_essentials.db'));parser.add_argument('--apply',action='store_true',required=True);args=parser.parse_args();populate(args.db)

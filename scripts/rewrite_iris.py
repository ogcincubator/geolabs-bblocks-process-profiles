#!/usr/bin/env python3
"""One-off rewrite of the IRIs of the generic activity types and of the process types (done 2026-11-27 with
alignment/alignment.csv; kept for traceability). Dry run by default, --apply to write. Run from the repo root."""
import csv,re,subprocess,sys,collections,os
root=os.getcwd(); dry='--apply' not in sys.argv
NEW='https://w3id.org/ogc/ospd/geolabs/'
GEN={r['geolabs_slug']:r['ospd_iri'] for r in csv.DictReader(open('alignment/alignment.csv'))}
PP='https://w3id.org/geolabs/ospd/process-profiles/process-type'
rules=[
 (re.compile(re.escape(PP)+r'/([a-z0-9-]+)/([a-z0-9-]+)(?![a-z0-9-])'), lambda m: NEW+'activity-type/'+m.group(1)+'-'+m.group(2), 'process type'),
 (re.compile(re.escape(PP)+r'(?![/a-z0-9-])'), lambda m: NEW+'activity-type/scheme', 'scheme'),
 (re.compile(r'https://w3id\.org/geolabs/ospd/generic-profiles/activity-type/([a-z0-9-]+)(?![a-z0-9-])'), lambda m: GEN[m.group(1)], 'generic type'),
]
files=subprocess.run(['git','ls-files','-z','--','.',':!build',':!alignment',':!scripts'],capture_output=True).stdout.decode().split('\0')
cnt=collections.Counter(); changed=0
for f in files:
    if not f or not os.path.isfile(f): continue
    try: t=open(f,encoding='utf-8').read()
    except Exception: continue
    o=t
    for rx,fn,name in rules:
        t,n=rx.subn(fn,t); cnt[name]+=n
    if t!=o:
        changed+=1
        if not dry: open(f,'w',encoding='utf-8').write(t)
print('files changed',changed,dict(cnt),'(dry run)' if dry else '(applied)')

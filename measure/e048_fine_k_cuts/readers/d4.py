import json,collections,sys
p=sys.argv[1]
caps={}
cum=0; per_plugin=collections.Counter(); scan_cap=collections.Counter(); first_scan_idx={}; last_scan_idx={}
seen=set(); n_distinct=0; idx384=None; snap=None; idx384_to=None
cc=[]; ev=[]
for i,line in enumerate(open(p)):
    e=json.loads(line); t=e['type']
    if t=='CaptureOpen': caps[e['capture']]=(e['ordinal'],e['dpi'])
    if t=='TileOutcome' and e['result']=='certified':
        k=(e['ty'],e['tx'],e['stream_id'])
        if k not in seen:
            seen.add(k); n_distinct+=1
            if n_distinct==384: idx384_to=i
    if t=='JobDone' and e['n_certificates']:
        n=e['n_certificates']; pl=e['plugin']
        if pl=='tiles.scan':
            c=e['subject'][3]; scan_cap[c]+=n
            first_scan_idx.setdefault(c,i); last_scan_idx[c]=i
        per_plugin[pl]+=n
        before=cum; cum+=n
        if before<384<=cum and idx384 is None:
            idx384=i; snap=(dict(scan_cap),dict(per_plugin))
    if t=='CloseCheck': cc.append((i,e['status'],e['certified']))
print('captures',caps)
print('total certs',cum, per_plugin)
print('scan per capture',{caps[c]:n for c,n in scan_cap.items()})
print('first/last scan cert idx',{caps[c]:(first_scan_idx[c],last_scan_idx[c]) for c in scan_cap})
print('384th cert via JobDone at idx',idx384,'(1-based',idx384+1,')', {caps[c]:n for c,n in snap[0].items()}, snap[1])
print('384th distinct TileOutcome certified at idx',idx384_to)
print('distinct certified tile-streams', n_distinct)
print('CloseCheck n',len(cc),'verified at',[x for x in cc if x[1]!='deferred'],'last event',i)
# streams already certified by first 1200 scan cert idx

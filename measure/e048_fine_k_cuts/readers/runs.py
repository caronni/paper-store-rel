import json,collections,sys
for run in sys.argv[1:]:
    caps={}; scan=collections.Counter(); seen=set(); pl=collections.Counter(); cc=collections.Counter()
    for line in open(run+'/events.jsonl'):
        e=json.loads(line); t=e['type']
        if t=='CaptureOpen': caps[e['capture']]=(e['ordinal'],int(e['dpi']))
        elif t=='JobDone' and e['n_certificates']:
            pl[e['plugin']]+=e['n_certificates']
            if e['plugin']=='tiles.scan': scan[caps[e['subject'][3]]]+=e['n_certificates']
        elif t=='TileOutcome' and e['result']=='certified': seen.add((e['ty'],e['tx'],e['stream_id']))
        elif t=='CloseCheck': cc[e['status']]+=1
    r14=sum(1 for k in seen if k[0]==14)
    tiles=set((a,b) for a,b,s in seen)
    print(run.split('/')[-2], 'streams',len(seen),'tiles',len(tiles),'row14',r14,'scan by cap',dict(sorted(scan.items())),'union',pl['tiles.union'],'closecheck',dict(cc))

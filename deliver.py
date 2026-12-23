"""Render one inspected plan and project evidence onto a case contract."""
import json, sys, hashlib
from pathlib import Path
from render import render, require


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def deliver(case_path, plan, out):
    case=read(case_path)
    contract=case['output_contract']
    keys=contract.get('required_fields',contract.get('required'))
    require(isinstance(keys,list) and all(isinstance(k,str) for k in keys),'map contract per references/rules.md')
    targets=case.get('targets') or plan['approved_targets']
    actual={r['id']:r['text'] for r in plan['labels']}
    require(targets==actual and len(actual)==len(plan['labels']),'id/order/text mismatch with approved targets')
    out=Path(out)
    out.mkdir(parents=True,exist_ok=True)
    name=plan.get('filename','figure.png')
    require(Path(name).name==name and name.endswith('.png'),'use a PNG basename')
    audit=out/'labels.json'
    render(dict(plan,output=str(out/name),audit=str(audit)))
    checks=read(audit)
    for item in checks['labels']:
        item['matches_table']=item['target']==targets[item['id']]
    fields=dict(case_id=case['case_id'],status='rendered',image=name,label_checks=checks['labels'],
                rendering=dict(backend='Pillow',previews=[name],status='ok'),
                sources=[Path(plan['source']).name],evidence=dict(outside_changed=checks['outside_changed'],
                sha256=hashlib.sha256((out/name).read_bytes()).hexdigest()),
                provenance=plan.get('provenance','Pillow local composition'),
                uncertainty=['Layout and table checked; visible transcription requires independent review.'])
    for alias,key in plan.get('aliases',{}).items():
        require(alias not in fields and key in fields,'invalid alias')
        fields[alias]=fields[key]
    result={'case_id':case['case_id']}
    for key in keys:
        require(key in fields,'unmapped required field: '+key)
        value=fields[key]
        spec=contract.get('properties',{}).get(key,{})
        if 'type' in spec:
            require(type(value) is {'string':str,'array':list,'object':dict,'integer':int,'boolean':bool,'number':float}.get(spec['type']),key+' type')
        require('enum' not in spec or value in spec['enum'],key+' enum')
        result[key]=value
    (out/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    return result


if __name__=='__main__':
    deliver(sys.argv[1],read(sys.argv[2]),sys.argv[3])

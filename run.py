"""Publish a verified stage, trying only explicitly authorized placements."""
import argparse,json,sys,time,tempfile
from pathlib import Path
from deliver import read,deliver
from PIL import Image


def execute(case,plan,dest):
    dest=Path(dest)
    if dest.exists():
        raise FileExistsError('use a fresh staging path')
    dest.parent.mkdir(parents=True,exist_ok=True)
    attempts=[]
    for positions in [{}]+plan.get('approved_moves',[]):
        rows=[dict(row,box=positions.get(row['id'],row['box'])) for row in plan['labels']]
        start=time.perf_counter()
        with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
            stage=Path(tmp)/'stage'
            try:
                result=deliver(case,dict(plan,labels=rows),stage)
            except ValueError as error:
                if not str(error).startswith(('no fit:', 'collision ', 'protected stroke ')):
                    raise
                attempts.append(dict(error=str(error),positions=positions,ms=round(1000*(time.perf_counter()-start),2)))
                continue
            if result!=read(stage/'result.json'):
                raise ValueError('result readback')
            with Image.open(stage/plan.get('filename','figure.png')) as im:
                im.verify()
            attempts.append(dict(positions=positions,ms=round(1000*(time.perf_counter()-start),2)))
            stage.rename(dest)
            print(json.dumps(attempts,ensure_ascii=False))
            return 0
    print(json.dumps(attempts,ensure_ascii=False),file=sys.stderr)
    return 1


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('case')
    cli.add_argument('plan')
    cli.add_argument('stage')
    args=cli.parse_args()
    try:
        sys.exit(execute(args.case,read(args.plan),args.stage))
    except (ValueError,TypeError,KeyError,OSError) as e:
        cli.error(str(e))

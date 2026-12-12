"""Replay the same final answers after removing one complete Markdown fence."""
from pathlib import Path
import json, hashlib, re, sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'src'))
from universal_matrix_engine import parse_submission,verify_matrix_payload

def main():
    source=ROOT/'telemetry/packet_scores_v21.json'
    receipt=json.loads(source.read_bytes())
    assert len(receipt['records'])==receipt['expected']
    directory=ROOT/'telemetry'
    attempts=[json.loads(r) for r in (directory/'packet_calls_v21.jsonl').read_text().splitlines()]
    lookup={x['output_sha256']:x['output'] for x in attempts if 'output'in x}
    tasks=json.loads((ROOT/'tasks/matrix_manifest.json').read_bytes())['tasks']
    cases={x['slug']:x['expected_bundle'] for x in tasks}
    for row in receipt['records']:
        text=lookup[row['output_sha256']]
        assert hashlib.sha256(text.encode()).hexdigest()==row['output_sha256']
        clean=re.fullmatch(r'\x60{3}(?:json)?\s*\n(.+?)\n\s*\x60{3}',text.strip(),flags=re.I|re.S)
        expected=cases[row['slug']]
        def score(value):
            return verify_matrix_payload(parse_submission(value),expected,set(expected['workspace_files']))
        assert score(text)['reward']==row['reward']
        alt=score(clean.group(1) if clean else text)
        row['diagnostic']=dict(single_fence=bool(clean),after_fence_removal=alt['reward'],checks=alt['checks'])
    for model,summary in receipt['summary'].items():
        rs=[r for r in receipt['records'] if r['model']==model]
        summary['fenced']=sum(r['diagnostic']['single_fence'] for r in rs)
        summary['after_fence_removal']=sum(r['diagnostic']['after_fence_removal']for r in rs)
        summary['failed_calls_retried']=sum('error' in r for r in attempts if r['request_sha256'] in {x['request_sha256']for x in rs})
        print(model,summary,[(r['reward'],r['diagnostic']['after_fence_removal'])for r in rs if r['family_id']=='FAM03'])
    cfg=json.loads((ROOT/'config/matrix_benchmark_grid.json').read_bytes())
    (directory/'packet_diagnostic_v21.json').write_text(json.dumps(receipt,indent=cfg['runtime']['json_indent'])+'\n')
if __name__=='__main__': main()

"""Runs the payload engine on a case: python tools/run_engine.py cases/<folder> [--decisions file] [--profile file] [--out dir] [--labels file]

The engine reads cases/<folder>/expected/payload.json and the reference pack, and nothing else of the case."""
import os, sys, json, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine.guard import guarded


def translate(folder, sheet, labels=None):
    """An answer sheet names a review item of an undated record by the case's own key for the document (RV-DATE-crewlist). The engine knows only document ids (RV-DATE-D016).
    This step, which runs before the engine and is not part of it, renames the items by the document ids in the labels."""
    path = labels or os.path.join(folder, 'labels', 'documents.json')
    labels = {l['document_key']: l['document_id'] for l in json.load(open(path))['labels']} if os.path.exists(path) else {}
    out = []
    for d in sheet:
        d = dict(d); iid = d['item_id']
        if iid.startswith('RV-DATE-'): d['item_id'] = 'RV-DATE-' + labels.get(iid[len('RV-DATE-'):], iid[len('RV-DATE-'):])
        out.append(d)
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('folder'); ap.add_argument('--decisions'); ap.add_argument('--profile'); ap.add_argument('--out'); ap.add_argument('--labels')
    a = ap.parse_args(); folder = os.path.abspath(a.folder)
    from engine.evaluation import Profile
    pf = a.profile or (os.path.join(folder, 'profile.json') if os.path.exists(os.path.join(folder, 'profile.json')) else None)
    prof = Profile(json.load(open(pf))) if pf else None
    decisions = translate(folder, json.load(open(a.decisions))['decisions'], a.labels) if a.decisions else None
    with guarded(folder, extra=[pf] if pf else []):
        from engine.run import run_case
        result, ev = run_case(folder, prof, decisions)
    out = a.out or os.path.join(folder, 'engine'); os.makedirs(out, exist_ok=True)
    json.dump(result, open(os.path.join(out, 'result.json'), 'w'), indent=1); pr = result['premium']
    print(f"{os.path.basename(folder)}: outcome {result['outcome']['code']}, final premium {pr['final_premium']:.2f}, findings {len(result['findings'])}")


if __name__ == '__main__': main()

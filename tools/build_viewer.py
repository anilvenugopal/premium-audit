"""Builds the example viewer: one HTML page holding the eight example pairs and a document map for each.

Usage: python tools/build_viewer.py <output.html>

The page shows each payload as a filled-in form and each result as a dashboard. Values extracted
from documents carry a sparkle mark, and selecting any value or cited fact opens its source.
"""
import json, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'builder'))
from parties import load_spec
PAIRS = [('w1', 'W1', 'c01-summit-roofing', ''), ('w5', 'W5', 'c05-general-contractor-ny-gl', ''), ('w6', 'W6', 'c06-trucking-multistate', ''),
         ('w8', 'W8', 'c08-cancelled-no-response', ''), ('w16', 'W16', 'c16-food-manufacturer-nc-gl', ''), ('w19-first', 'W19 first audit', 'c19-hvac-ma-dispute', 'first/'),
         ('w19-revised', 'W19 revision', 'c19-hvac-ma-dispute', ''), ('w21', 'W21', 'c21-oregon-washington-stopgap', '')]

def main(out_path):
    out = []
    for key, label, folder, sub in PAIRS:
        d = f'cases/{folder}'
        labs = json.load(open(f'{d}/labels/documents.json'))['labels']
        docs = {l['document_id']: {'file': l['file'], 'type': next((pg['doc_type'] for pg in l['pages'] if pg.get('doc_type') != 'blank_page'), 'other') if l['pages'] else 'other',
                                   'rendering': l.get('rendering', 'native')} for l in labs}
        ent = load_spec(f'{d}/spec.json')['entities'][0]
        out.append({'key': key, 'label': label, 'insured': ent['name'], 'city': ent['city'], 'payload': json.load(open(f'{d}/expected/{sub}payload.json')),
                    'result': json.load(open(f'{d}/expected/{sub}result.json')), 'docs': docs})
    page = open('tools/viewer_template.html').read().replace('__DATA__', json.dumps(out, separators=(',', ':')).replace('</', '<\\/'))
    open(out_path, 'w').write(page)

if __name__ == '__main__': main(sys.argv[1])

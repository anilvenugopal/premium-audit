"""The case library the demonstration offers: the audits (W1 to W23 and the cases added after them) and the new business application, read-only.

Nothing here changes a case. A case folder holds the documents, the payload (the input), the answer key and the stored results; the server reads them and never writes in them."""
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))


class Item:
    """One thing the demonstration can run: an audit case, or the application."""

    def __init__(self, id, kind, folder):
        self.id, self.kind, self.folder = id, kind, folder
        self.payload_path = os.path.join(folder, 'expected', 'payload.json') if kind == 'audit' else os.path.join(folder, 'application.json')
        self.labels_path = os.path.join(folder, 'labels', 'documents.json')
        self.code = os.path.basename(folder).split('-')[0] if kind == 'audit' else None      # c02: the name the accepted-difference notes use

    @property
    def number(self): return int(self.id[1:])
    @property
    def sheet_path(self): return os.path.join(self.folder, 'hitl.json')
    @property
    def has_sheet(self): return os.path.exists(self.sheet_path)
    @property
    def key_result_path(self): return os.path.join(self.folder, 'expected', 'result.json')
    @property
    def key_after_hitl_path(self): return os.path.join(self.folder, 'expected', 'after_hitl', 'result.json')
    def key_matching(self, name):
        return json.load(open(os.path.join(self.folder, 'expected', name + '.json') if self.kind == 'audit' else os.path.join(self.folder, name + '.json')))
    @property
    def profile_path(self): return os.path.join(self.folder, 'profile.json')

    def payload(self): return json.load(open(self.payload_path))

    def documents(self):
        if not os.path.exists(self.labels_path): return []
        out = []
        for l in json.load(open(self.labels_path))['labels']:
            out.append({'document_id': l['document_id'], 'file': l.get('attachment') or l['file'], 'container': l['file'], 'rendering': 'attachment' if l.get('attachment') else l.get('rendering', 'native'),
                        'type': next((pg['doc_type'] for pg in l['pages'] if pg['doc_type'] != 'blank_page'), 'blank_page'), 'pages': len(l['pages'])})
        return out

    def summary(self):
        p = self.payload(); ni = p['policy']['named_insureds'][0]
        a = ((ni.get('addresses') or [{}])[0].get('address') or {}).get('value') or {}
        tests = ''
        sp = os.path.join(self.folder, 'spec.json')
        if self.kind == 'audit' and os.path.exists(sp): tests = ((json.load(open(sp)).get('guide') or {}).get('summary')) or ''
        return {'id': self.id, 'label': 'W%d' % self.number, 'kind': self.kind, 'insured': ni['name']['value'], 'location': ', '.join(x for x in (a.get('city'), a.get('state')) if x),
                'line': p['header'].get('line'), 'tests': tests, 'has_sheet': self.has_sheet, 'documents': len(self.documents())}


def items():
    out = [Item('w%d' % int(os.path.basename(f)[1:3]), 'audit', f) for f in sorted(glob.glob(os.path.join(ROOT, 'cases', 'c*')))]
    out += [Item('w24', 'application', os.path.dirname(f)) for f in sorted(glob.glob(os.path.join(ROOT, 'applications', '*', 'application.json')))]
    return sorted(out, key=lambda i: int(i.id[1:]))      # in case order, so a case added to the suite appears in its place


def get(item_id): return next((i for i in items() if i.id == item_id), None)

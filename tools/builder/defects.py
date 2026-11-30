"""Defect operators.

A defect is a planned departure of a document from the truth. Each operator changes a copy of a
document's values, or the document plan, and appends a record to the defect register. The truth is
never changed. The expected result is computed from the truth, so it states the correct handling of
every defect.

Operators that act on values before printing: transposed_digits, wrong_period_label,
total_not_footing, numbers_as_text, override_value. Operators that act on the plan: omit_document,
duplicate_document, missing_part. The operator declare records a defect that the specification
writes into document content directly, such as a self-audit form that conflicts with the payroll
records.

Register record fields:

| Field | Content |
| --- | --- |
| issue_id | Identifier from the specification |
| rule | Data quality rule number in Section 11 of the primer |
| kind | missing, conflicting, duplicated, quality or corrected |
| documents | Document identifiers involved |
| fields | Payload paths or document fields involved |
| description | What is wrong, in plain words |
| true_value, shown_value | The correct value and the value printed, where a value changed |
| resolution | The handling the result must show |
| affects_premium | Whether a wrong handling would change premium |
"""
from decimal import Decimal as D

def transpose(value):
    """Swaps the first pair of adjacent unequal digits in the whole-dollar part of a value."""
    s = f'{D(value):.2f}'; whole, cents = s.split('.')
    digits = list(whole)
    for i in range(len(digits) - 1):
        if digits[i].isdigit() and digits[i + 1].isdigit() and digits[i] != digits[i + 1]:
            digits[i], digits[i + 1] = digits[i + 1], digits[i]; break
    return D(''.join(digits) + '.' + cents)

def apply_value_defects(defs, doc, values, register, doc_ids):
    """Applies every value defect aimed at this document. Returns the changed copy of the values."""
    v = dict(values)
    for d in defs:
        if d.get('document') != doc['key']: continue
        op = d['op']
        if op == 'transposed_digits':
            true = D(v[d['field']]); shown = transpose(true); v[d['field']] = shown
            register.append(dict(issue_id=d['id'], rule=17 if d.get('correction') else 18, kind='corrected' if d.get('correction') else 'quality', documents=[doc_ids[doc['key']]],
                                 fields=[d['payload_field']], description=d['description'], true_value=str(true), shown_value=str(shown),
                                 resolution='used_correction' if d.get('correction') else 'used_independent_source', affects_premium=d.get('affects_premium', False)))
            d['_true'], d['_shown'] = true, shown
        elif op == 'wrong_period_label':
            v['header_period'] = d['label']
            register.append(dict(issue_id=d['id'], rule=18, kind='quality', documents=[doc_ids[doc['key']]], fields=[d['payload_field']], description=d['description'],
                                 shown_value=d['label'], resolution='corrected_value', affects_premium=False))
        elif op == 'total_not_footing':
            v['total_error'] = (d['quarter'], d['delta'])
            register.append(dict(issue_id=d['id'], rule=18, kind='quality', documents=[doc_ids[doc['key']]], fields=[d['payload_field']], description=d['description'],
                                 resolution='corrected_value', affects_premium=d.get('affects_premium', True)))
        elif op == 'override_value':
            true = v.get(d['field']); v[d['field']] = d['value']
            register.append(dict(issue_id=d['id'], rule=d['rule'], kind=d['kind'], documents=[doc_ids[doc['key']]], fields=[d['payload_field']], description=d['description'],
                                 true_value=str(true), shown_value=str(d['value']), resolution=d['resolution'], affects_premium=d.get('affects_premium', False)))
        elif op == 'numbers_as_text':
            v['text_cells'] = [tuple(x) for x in d['cells']]
            register.append(dict(issue_id=d['id'], rule=9, kind='quality', documents=[doc_ids[doc['key']]], fields=[d['payload_field']], description=d['description'],
                                 resolution='corrected_value', affects_premium=False))
    return v

def record_plan_defect(d, register, doc_ids):
    """Records a defect that acts on the plan or is written into document content."""
    docs = [doc_ids[k] for k in d.get('documents', [d.get('document')]) if k in doc_ids]
    kinds = {'omit_document': ('missing', 1), 'missing_part': ('missing', 1), 'duplicate_document': ('duplicated', 16)}
    kind, rule = kinds.get(d['op'], (d.get('kind'), d.get('rule')))
    rec = dict(issue_id=d['id'], rule=d.get('rule', rule), kind=d.get('kind', kind), documents=docs, fields=d.get('payload_fields', []), description=d['description'],
               resolution=d['resolution'], affects_premium=d.get('affects_premium', False))
    if d.get('record_type'): rec['record_type'] = d['record_type']
    if d.get('first_only'): rec['first_only'] = True
    register.append(rec)

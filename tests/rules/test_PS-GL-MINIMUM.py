"""Unit tests for rule PS-GL-MINIMUM: General liability minimum premium.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'PS-GL-MINIMUM'


def test_normal():
    ev = make(E.GLEvaluation, on=dt.date(2025, 6, 1), state='NY', carrier='Allegheny Atlantic Insurance Company'); minp = ev.pack.one('carrier_rating_values', ev.as_of, carrier=ev.carrier, state='NY', item='gl_minimum_premium')['value']
    ctx, _ = run(RULE, ev, exp={}, vars_={'std': minp + 1000})
    assert ctx.vars['fin'] == minp + 1000


def test_version_boundary():
    check_version_boundary(RULE)


def test_minimum_applies():
    ev = make(E.GLEvaluation, on=dt.date(2025, 6, 1), state='NY', carrier='Allegheny Atlantic Insurance Company'); minp = row('carrier_rating_values', carrier=ev.carrier, state='NY', item='gl_minimum_premium')['value'] if False else ev.pack.one('carrier_rating_values', ev.as_of, carrier=ev.carrier, state='NY', item='gl_minimum_premium')['value']
    ctx, _ = run(RULE, ev, exp={}, vars_={'std': D(1), 'steps_on': True})
    assert ctx.vars['fin'] == minp


def test_minimum_does_not_apply():
    ev = make(E.GLEvaluation, on=dt.date(2025, 6, 1), state='NY', carrier='Allegheny Atlantic Insurance Company'); minp = ev.pack.one('carrier_rating_values', ev.as_of, carrier=ev.carrier, state='NY', item='gl_minimum_premium')['value']
    ctx, _ = run(RULE, ev, exp={}, vars_={'std': minp + 1000})
    assert ctx.vars['fin'] == minp + 1000


def test_missing_input_holds():
    ctx, entry = run(RULE, make(E.GLEvaluation, on=dt.date(2025, 6, 1), state='NY', carrier='Allegheny Atlantic Insurance Company'))
    assert entry is not None and entry.get('held') is True and ctx.acc['missing'][0]['input'] == 'exp'

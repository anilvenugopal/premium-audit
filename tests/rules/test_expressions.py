"""The expression language: what it allows and what it refuses."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
import expr

def ev_(text, **ctx): return expr.run(text, ctx)

def test_arithmetic_is_decimal():
    assert ev_('0.1 + 0.2') == D('0.3') and isinstance(ev_('1 / 3'), D)
    assert ev_('2 * (3 + 4) - 1') == D(13)

def test_comparisons_and_logic():
    assert ev_('due <= tolerance and due >= -tolerance', due=D('500'), tolerance=D('500')) is True
    assert ev_('due <= tolerance and due >= -tolerance', due=D('500.01'), tolerance=D('500')) is False
    assert ev_('not review_needed or due > 0', review_needed=True, due=D(1)) is True
    assert ev_("state in ['GA', 'TN']", state='TN') and not ev_("state in ['GA', 'TN']", state='CA')

def test_dates_and_functions():
    assert ev_('days_between(2025-01-01, 2025-01-31)') == D(30) and ev_('weeks_between(2025-01-01, 2025-01-15)') == D(2)
    assert ev_('min(3, 1, 2)') == D(1) and ev_('max(3, 1, 2)') == D(3) and ev_('sum(1, 2, 3)') == D(6)
    assert ev_('round(2.345, 2)') == D('2.35') and ev_('round(2.344, 2)') == D('2.34')
    assert ev_('prorate(1200, 3, 12)') == D(300)

def test_dotted_paths_and_lookup():
    assert ev_('policy.limit * 2', policy={'limit': D(5)}) == D(10)
    assert ev_("lookup('rule_parameters', 'x') + 1", __lookup__=lambda t, k: 4) == D(5)

@pytest.mark.parametrize('text', ['open(1)', 'x = 1', 'a; b', '__import__(1)', 'sorted(1)', '1 +', '(1', "'unterminated", 'a.b(1)', 'a if b else c', '[x for x in y]'])
def test_refuses_anything_else(text):
    with pytest.raises(expr.ExpressionError): expr.parse(text)

def test_a_missing_value_is_an_error():
    with pytest.raises(expr.ExpressionError): ev_('missing + 1')

@pytest.mark.parametrize('text', ['lambda', 'for', 'import'])
def test_a_keyword_of_another_language_is_only_a_value_name(text):
    with pytest.raises(expr.ExpressionError): ev_(text)   # no such value, and nothing runs

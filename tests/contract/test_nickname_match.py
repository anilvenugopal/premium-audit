"""The MDM simulation matches an officer printed in a short form of the name, and says so in the evidence."""
import os, sys, json
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, 'tools')]
import matching_response as MR


def test_a_short_first_name_with_the_same_family_name_matches():
    assert MR.nickname_of('Greg Haines', 'Gregory Haines') and MR.nickname_of('Gregory Haines', 'Greg Haines')


def test_a_different_family_name_or_first_name_does_not_match():
    assert not MR.nickname_of('Greg Hanes', 'Gregory Haines') and not MR.nickname_of('Gary Haines', 'Gregory Haines') and not MR.nickname_of('Haines', 'Gregory Haines')


def test_w5_response_reports_the_nickname_match_for_pinnacle():
    r = json.load(open(os.path.join(ROOT, 'cases', 'c05-general-contractor-ny-gl', 'expected', 'mdm_response.json')))
    rel = next(x for x in r['relationships'] if x['signal'] == 'officer_overlap')
    nick = [e for e in rel['evidence'] if e.get('matched_by') == 'nickname']
    assert len(nick) == 1 and nick[0]['officer'] == 'Greg Haines' and nick[0]['matched_to'] == 'Gregory Haines' and nick[0]['entity'] == 'Pinnacle Mechanical LLC'
    assert any('nickname_match' in p['signals'] for p in r['per_party'])

import unittest,sys,json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'faro'),str(root/'manu-os')]
from offer_audit import audit_offers,ComparisonRejected
from review_scorecard import make_scorecard,DIMENSIONS
class OfferTests(unittest.TestCase):
 def setUp(self):
  self.raw=(root/'faro/supplier_quotes_demo_v1.json').read_bytes()
 def test_expected_winner(self):
  result=audit_offers(self.raw)
  self.assertEqual(result['winner_id'],'OF-A')
  self.assertEqual(result['source_sha256'],hashlib.sha256(self.raw).hexdigest())
 def test_ineligible(self):
  result=audit_offers(self.raw)
  self.assertFalse(next(x for x in result['offers'] if x['id']=='OF-B')['eligible'])
 def test_duplicate_json(self):
  with self.assertRaises(ComparisonRejected):audit_offers(b'{"a":1,"a":2}')
 def test_wrong_type(self):
  a=json.loads(self.raw);a['requirements']['units']=True
  with self.assertRaises(ComparisonRejected):audit_offers(json.dumps(a).encode())
class ReviewTests(unittest.TestCase):
 def test_unscored(self):
  r=make_scorecard({'fixture':'synthetic-dialogue-v1','model':'demo','turns':[{'index':1,'scenario':'synthetic','status':'ok'}]})
  self.assertFalse(r['human_review_complete'])
  self.assertEqual(r['turns'][0]['ratings'],dict.fromkeys(DIMENSIONS))
 def test_wrong_fixture(self):
  with self.assertRaises(ValueError):make_scorecard({'fixture':'real'})
 def test_turn_limit(self):
  with self.assertRaises(ValueError):make_scorecard({'fixture':'synthetic-dialogue-v1','turns':[{}]*21})

import copy
import json
from pathlib import Path
import unittest
from src.analysis import assess
from src.core import InputError

FIXTURE = Path(__file__).resolve().parents[1] / 'data' / 'synthetic.json'


class AssessmentTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(FIXTURE.read_text(encoding='utf-8'))

    def test_deterministic(self):
        self.assertEqual(assess(self.data), assess(copy.deepcopy(self.data)))

    def test_unknown_root_field_rejected(self):
        self.data['unexpected'] = True
        with self.assertRaises(InputError):
            assess(self.data)

    def test_wrong_root_type_rejected(self):
        with self.assertRaises(InputError):
            assess([])

    def test_fixture_states(self):
        result = assess(self.data)
        self.assertEqual(result['verified_closed'], 1)
        self.assertEqual(result['critical_high_unclosed'], 1)
        self.assertEqual([x['status'] for x in result['findings']], ['verified_closed', 'pending_retest', 'accepted_not_closed'])

    def test_same_reviewer_is_not_independent(self):
        self.data['findings'][0]['retest']['tester'] = 'team-a'
        self.assertEqual(assess(self.data)['findings'][0]['status'], 'invalid_retest')

    def test_prior_retest_cannot_close(self):
        self.data['findings'][0]['retest']['at'] = '2027-01-02T10:00:00Z'
        self.assertEqual(assess(self.data)['findings'][0]['status'], 'invalid_retest')

    def test_failed_retest_stays_open(self):
        self.data['findings'][0]['retest']['result'] = 'fail'
        self.assertEqual(assess(self.data)['findings'][0]['status'], 'retest_failed')

    def test_duplicate_finding_rejected(self):
        self.data['findings'].append(copy.deepcopy(self.data['findings'][0]))
        with self.assertRaises(InputError):
            assess(self.data)

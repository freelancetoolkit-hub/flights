"""Tests for source isolation and non-breaking NDC stub."""
import unittest
from source_base import FareQuery, SourceResult
from source_ndc import NdcSource
from source_registry import read_sources

class Broken:
    name='broken'
    def search(self, query): raise RuntimeError('private error')

class Empty:
    name='empty'
    def search(self, query): return SourceResult(True, [], 'empty')

class AdapterTests(unittest.TestCase):
    def test_ndc_unconfigured_is_inert(self):
        result=NdcSource().search(FareQuery('CAI','ASW','2026-12-20',1))
        self.assertFalse(result.configured)
        self.assertEqual(result.options, [])
        self.assertIn('no request made',result.message)

    def test_ndc_credentials_do_not_activate_undocumented_api(self):
        result=NdcSource(lambda:{'agency_code':'a','username':'u','password':'p'}).search(FareQuery('CAI','ASW','2026-12-20',1))
        self.assertFalse(result.configured)
        self.assertEqual(result.options, [])


    def test_travelpayouts_counts_requests_and_raw_offers_without_logging_secret(self):
        import json
        from unittest.mock import patch
        from source_travelpayouts import TravelpayoutsDataSource

        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self, *args): return json.dumps({"success": True, "data": [
                {"price": 100, "flight_number": "83", "airline": "NP"},
                {"price": 120, "flight_number": "84", "airline": "NP"},
            ]}).encode()

        source = TravelpayoutsDataSource(token="do-not-log")
        with patch("source_travelpayouts.urlopen", return_value=Response()) as opener:
            result = source.search(FareQuery("CAI", "ASW", "2026-12-15", 1, "83"))
        self.assertEqual(opener.call_count, 1)
        self.assertTrue(result.configured)
        self.assertEqual(len(result.options), 1)
        self.assertEqual(source.request_count, 1)
        self.assertEqual(source.fares_returned_count, 2)

    def test_failure_is_isolated(self):
        rows=read_sources(FareQuery('CAI','ASW','2026-12-20',1),[Broken(),Empty()])
        self.assertEqual([name for name,_ in rows],['broken','empty'])
        self.assertFalse(rows[0][1].configured)
        self.assertTrue(rows[1][1].configured)

if __name__=='__main__': unittest.main()

"""Metadata-only provider quote boundary; no SDK or network needed."""
import os
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import Mock,patch
from provider_audit import estimate

class ProviderAuditTests(unittest.TestCase):
    def test_quote_only(self):
        metadata=SimpleNamespace(get_cost=Mock(return_value=0.12))
        client=SimpleNamespace(metadata=metadata)
        sdk=SimpleNamespace(Historical=Mock(return_value=client))
        with patch.dict(os.environ,{"DATABENTO_API_KEY":"fixture"}),patch.dict(sys.modules,{"databento":sdk}):
            r=estimate("MNQU6","2026-08-16T22:00:00Z","2026-08-17T13:33:00Z","ohlcv-1s")
        metadata.get_cost.assert_called_once_with(dataset="GLBX.MDP3",symbols=["MNQU6"],stype_in="raw_symbol",
            schema="ohlcv-1s",start="2026-08-16T22:00:00Z",end="2026-08-17T13:33:00Z")
        self.assertEqual(r["status"],"estimate_only_no_download")
        self.assertEqual(r["estimated_usd"],"0.12")
    def test_missing_key(self):
        with patch.dict(os.environ,{"DATABENTO_API_KEY":""}):
            with self.assertRaisesRegex(RuntimeError,"missing"):estimate("MNQU6","a","b","ohlcv-1s")
    def test_cli_accepts_ohlcv(self):
        from provider_audit import main
        for schema in ("ohlcv-1s","ohlcv-1m"):
            with patch.object(sys,"argv",["provider_audit.py","estimate","--symbol","NQU6","--start","2026-08-19T22:00:00Z","--end","2026-08-20T13:41:00Z","--schema",schema]),patch("provider_audit.estimate",return_value={}) as quote,patch("builtins.print"):
                main()
            quote.assert_called_once_with("NQU6","2026-08-19T22:00:00Z","2026-08-20T13:41:00Z",schema)

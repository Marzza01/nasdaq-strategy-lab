import unittest
from fede_b2026_htf_context_coverage_audit import parse_svg_panel_counts,build_report

def svg():
    labels=[]
    for name,count in (("Semanal",1),("Diario",6),("4H",12),("1H",12),("15m",12)):
        labels.extend([f"Contexto {name} (velas completas hasta el IFVG)","05-25 18:00",f"{count} bars"])
    return "<svg xmlns='http://www.w3.org/2000/svg'>"+"".join(f"<text>{x}</text>" for x in labels)+"</svg>"

class HtfContextCoverageTests(unittest.TestCase):
    def test_panel_parser(self):
        r=parse_svg_panel_counts(svg())
        self.assertEqual({k:v["bar_count"] for k,v in r.items()},
            dict(weekly=1,daily=6,**{"4h":12,"1h":12,"15m":12}))
        self.assertEqual(r["weekly"]["visible_time_labels"],["05-25 18:00"])

    def test_missing_or_ambiguous_panel_fails_closed(self):
        x=svg().replace("</svg>","<text>Contexto Semanal (velas completas hasta el IFVG)</text></svg>")
        with self.assertRaises(ValueError):parse_svg_panel_counts(x)
        x=svg().replace("<text>1 bars</text>","<text>1 bars</text><text>2 bars</text>")
        with self.assertRaises(ValueError):parse_svg_panel_counts(x)

    def test_real_six_event_coverage_and_causality(self):
        r=build_report()
        self.assertEqual(r["summary"],dict(events=6,single_prior_week_only=1,multiple_prior_weeks=5,
            all_svg_counts_match=True,all_selected_bars_pre_event=True,manual_adjudications=0,signals=0,backtest_trades=0))
        self.assertEqual(r["data_first_trading_date"],"2026-05-26")
        self.assertEqual(r["separate_april_1m_sample_dates"],[
            "2026-04-06","2026-04-07","2026-04-08","2026-04-09","2026-04-10"])
        self.assertFalse(r["april_sample_is_contiguous_with_mnq_sample"])
        self.assertEqual(r["april_to_mnq_gap_calendar_days"],46)
        june=next(x for x in r["rows"] if x["trading_date"]=="2026-06-03")
        self.assertEqual(june["weekly_bar_count"],1)
        self.assertEqual(june["weekly_weeks"][0]["week_key"],"2026-W22")
        self.assertEqual(june["weekly_weeks"][0]["session_count"],4)
        self.assertFalse(june["multiweek_swing_sequence_visible"])
        self.assertEqual((june["daily_bar_count"],june["four_hour_bar_count"],june["one_hour_bar_count"],june["fifteen_minute_bar_count"]),(6,12,12,12))
        for x in r["rows"]:
            self.assertTrue(x["panel_counts_match_svg"])
            self.assertTrue(x["all_selected_bars_pre_event"])
            self.assertIsNone(x["weekly_bias_annotation"])
            self.assertIsNone(x["manual_adjudication"])
            if x["trading_date"]!="2026-06-03":
                self.assertEqual(x["weekly_bar_count"],6)
                self.assertEqual([w["session_count"] for w in x["weekly_weeks"]],[5]*6)

if __name__=="__main__":unittest.main()

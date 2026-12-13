import json
"""Native Tk smoke with synthetic records and actual backup/restore."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from datetime import timedelta
import tkinter as tk
from fede_integrated_journal_ui import IntegratedJournalUI,ChartAssets
from fede_local_journal_store import JournalStore,canonical,encode
from fede_local_opportunity_store import OpportunityStore
from fede_joint_journal_backup import inspect
from fede_2026_source_schedule import NY
from test_fede_partial_entry_review import fixture,event
def main():
    with TemporaryDirectory() as tmp:
        p=Path(tmp);old=p/"j.db";comp=p/"partial.db";assets=p/"assets"
        with JournalStore(old) as j,OpportunityStore(p/"o.db") as o:
            q=fixture();day=q["as_of"].astimezone(NY).date()
            a=j.save(record=dict(day=day,session="NY_AM",as_of=q["as_of"],status="unresolved",reason=None,context={},trades=[],evidence_ref="fixture"),expected_revision=0)
            record=dict(**q,day=day,session="NY_AM",trade_id="partial-1",order_id="order-1",parent_revision=1,parent_row_hash=a["row_hash"],evidence_ref="fixture",notes=None)
            f=p/"input.json";f.write_text(canonical(encode(record)),encoding="utf-8")
            root=tk.Tk();root.withdraw()
            try:
                ui=IntegratedJournalUI(root,j,ChartAssets(assets),o,companion_path=comp,legacy_path=old,assets_path=assets)
                root.update_idletasks();assert len(ui.tabs.tabs())==15
                ui.refresh_partial();assert not comp.exists()
                ui.load_partial(f);assert ui.save_partial()["revision"]==1
                record["events"].append(event(5,"exit",104,1));record["as_of"]+=timedelta(seconds=1)
                f.write_text(canonical(encode(record)),encoding="utf-8")
                ui.load_partial(f);ui.partial_reason.set("additional fill");assert ui.save_partial()["revision"]==2
                assert len(ui.show_history())==2
                # Guided revision of the same imported order; preserve both earlier rows.
                old_rows=ui.show_history()
                guided=ui.open_guided_partial();assert ui.open_guided_partial() is guided
                guided.existing.set("partial-1");guided.load_existing()
                assert not guided.dirty()
                guided.vars["notes"].set("guided correction")
                guided.reason.set("manual review")
                assert guided.dirty()
                with patch.object(guided,"confirm_discard",return_value=False):
                    guided.new_draft();assert guided.vars["notes"].get()=="guided correction"
                    guided.load_existing();assert guided.vars["notes"].get()=="guided correction"
                    guided.close();assert guided.window.winfo_exists()
                    with patch.object(ui,"confirm_discard",return_value=True):
                        ui.close();assert root.winfo_exists()
                guided.preview();third=guided.save()
                assert third["revision"]==3 and not guided.dirty()
                assert ui.show_history()==old_rows+[third]
                guided.close();assert not guided.window.winfo_exists()
                # JSON import remains compatible with the revision created via the form.
                from fede_partial_journal_store import decode
                record=decode(third["input"]);record["notes"]="JSON correction"
                f.write_text(canonical(encode(record)),encoding="utf-8")
                ui.load_partial(f);ui.partial_reason.set("JSON after guided")
                fourth=ui.save_partial();assert fourth["revision"]==4
                assert ui.show_history()==old_rows+[third,fourth]
                print("Guided/JSON coexistence and draft guard PASS",flush=True)
                archive=p/"joint.zip"
                with patch("fede_integrated_journal_ui.filedialog.asksaveasfilename",return_value=str(archive)):m=ui.backup_joint()
                with patch("fede_integrated_journal_ui.filedialog.askopenfilename",return_value=str(archive)):assert ui.verify_joint()==m
                with patch("fede_integrated_journal_ui.filedialog.askopenfilename",return_value=str(archive)),patch("fede_integrated_journal_ui.filedialog.askdirectory",return_value=str(p)),patch("tkinter.simpledialog.askstring",return_value="restored"):assert ui.restore_joint()==m
                assert inspect(old,comp)==inspect(p/"restored/journal.sqlite3",p/"restored/partial.sqlite3")
                assert j.list_records()==[a]
                from test_fede_day33_opportunity_review import fixture as opp,ev
                from test_fede_local_chart_assets import png
                oq=opp();scope=oq["origin"]["value"]
                ref=ChartAssets(assets).add_bytes(scope=scope,data=png())
                oq["fields"]["ideal_chart_refs"]=ev([ref])
                saved=o.save(record=oq,expected_revision=0)
                editor=ui.open_opportunities();assert ui.open_opportunities() is editor
                assert editor.editor.open(scope,oq["opportunity_id"],oq["as_of"])==saved["input"]
                opp_archive=p/"opportunities.zip"
                with patch("fede_integrated_journal_ui.filedialog.asksaveasfilename",return_value=str(opp_archive)):om=ui.backup_opportunities()
                assert len(om["assets"])==1
                with patch("fede_integrated_journal_ui.filedialog.askopenfilename",return_value=str(opp_archive)):assert ui.verify_opportunities()==om
                with patch("fede_integrated_journal_ui.filedialog.askopenfilename",return_value=str(opp_archive)),patch("fede_integrated_journal_ui.filedialog.askdirectory",return_value=str(p)),patch("tkinter.simpledialog.askstring",return_value="opp-restored"):assert ui.restore_opportunities()==om
                with OpportunityStore(p/"opp-restored/database.sqlite3") as restored:
                    assert restored.history(origin=scope,opportunity_id=oq["opportunity_id"])==[saved]
                assert ChartAssets(p/"opp-restored/assets").read(scope=scope,reference=ref)==ChartAssets(assets).read(scope=scope,reference=ref)
                with patch.object(ui,"confirm_discard",return_value=True),patch.object(editor,"confirm_discard",return_value=False):
                    ui.close();assert root.winfo_exists()
                editor.root.destroy();assert ui.open_opportunities() is not editor
                from test_fede_partial_journal_lifecycle import case
                from fede_partial_journal_store import PartialJournal
                with PartialJournal(comp,old) as cj:packet,_=case(j,cj,"ASIA_PM",-1)
                f=p/"lifecycle.json";f.write_text(canonical(encode(packet)),encoding="utf-8")
                r=ui.load_lifecycle(f);assert r["review"]["ledger_execution_linked"]
                output=p/"lifecycle-result.json"
                with patch("fede_integrated_journal_ui.filedialog.asksaveasfilename",return_value=str(output)):ui.export_lifecycle()
                from json import loads
                assert loads(output.read_text(encoding="utf-8"))==r
                from test_fede_m1_evidence_store import EvidenceTests
                from test_fede_live_observer_store import CFG
                from fede_m1_evidence_store import encode as tagged
                ef=EvidenceTests()
                try:
                    ef.setUp()
                    manifest=p/"m1-pair.json";config=dict(CFG,day=CFG["day"].isoformat())
                    manifest.write_text(canonical(dict(observer=str(ef.parent),evidence=str(ef.path),config=config)),encoding="utf-8")
                    assert ui.load_m1_pair(manifest)==[]
                    request=p/"m1-request.json";request.write_text(canonical(tagged(dict(**ef.anchor,expected_head=None,review_inputs=dict(record_id=ef.risk["record_id"])))),encoding="utf-8")
                    saved=ui.save_m1_path(request);assert ui.refresh_m1()[0]["row_hash"]==saved["row_hash"]
                    dest=p/"m1-result.json"
                    with patch("fede_integrated_journal_ui.filedialog.asksaveasfilename",return_value=str(dest)):assert ui.export_m1_selected()==saved
                    assert loads(dest.read_text(encoding="utf-8"))==saved
                    q=ui.show_m1_checklist();assert len(q["conditions"])==7 and not q["execution_authorized"]
                    checklist=p/"m1-checklist.json"
                    with patch("fede_integrated_journal_ui.filedialog.asksaveasfilename",return_value=str(checklist)):assert ui.export_m1_checklist()==q
                    assert loads(checklist.read_text(encoding="utf-8"))==q
                    from test_fede_m1_selection433 import request as selection_request
                    sel=p/"m1-poi-selection.json";sel.write_text(canonical(selection_request(saved)),encoding="utf-8")
                    local=ui.load_m1_poi(sel)
                    assert local["saved_row_hash"]==saved["row_hash"] and not local["execution_authorized"]
                    dest=p/"m1-poi-local.json"
                    assert ui.export_m1_poi_path(dest)==local and loads(dest.read_text(encoding="utf-8"))==local
                    ui.m1_choice.set("foreign")
                    try:ui.export_m1_poi_path(p/"foreign.json");raise AssertionError("Stale export accepted")
                    except ValueError:pass
                    assert not (p/"foreign.json").exists()
                    ui.m1_choice.set(saved["row_hash"])
                    assert ui.load_m1_poi(sel)==local
                    bad=selection_request(saved);bad["row_hash"]="foreign"
                    badpath=p/"bad-poi.json";badpath.write_text(canonical(bad),encoding="utf-8")
                    try:ui.load_m1_poi(badpath);raise AssertionError("Foreign selection accepted")
                    except ValueError:pass
                    assert ui.m1_poi_state is None
                    # New revision route requires a previously declared context.
                    request.write_text(canonical(tagged(dict(**ef.anchor,expected_head=saved["row_hash"],review_inputs={k:v for k,v in ef.risk.items() if k not in ef.anchor}))),encoding="utf-8")
                    base=ui.save_m1_path(request)
                    revision=p/"m1-condition-revision.json"
                    revision.write_text(canonical(tagged(dict(parent_row_hash=base["row_hash"],expected_head=base["row_hash"],
                        changes=dict(path_clarity=dict(value="confirmed",available_at=ef.risk["context_packet"]["context"]["as_of"],evidence_ref="synthetic reviewer"))))),encoding="utf-8")
                    amended=ui.revise_m1_path(revision)
                    assert amended["input"]["revision_parent_hash"]==base["row_hash"]
                    assert ui.m1_choice.get()==amended["row_hash"]
                    ck=ui.show_m1_checklist()
                    assert next(x for x in ck["conditions"] if x["condition"]=="path_clarity")["reviewer_evidence"]["value"]=="confirmed"
                    assert not ck["execution_authorized"]
                    # Explicit synthetic history bound to a new saved review.
                    from fede_live_observer_store import ObserverStore
                    from fede_m1_evidence_store import M1EvidenceStore
                    from fede_2026_model_review_contract import htf_history_ranges
                    from fede_2026_bound_context_review import digest
                    with ObserverStore(ef.parent,**CFG) as obs:
                        origin=obs.observer.prefix_start
                        minutes=[[(a+timedelta(minutes=i)).isoformat(),400,404,396,400] for a,b in htf_history_ranges(origin,5) for i in range((b-a)//timedelta(minutes=1))]
                        h=dict(config_sha256=obs.observer.config_sha256,input_kind="synthetic_test",feed_id=CFG["feed_id"],contract=CFG["contract"],provenance="synthetic_test",available_at=origin.isoformat(),prefix_start=origin.isoformat(),minutes=minutes)
                    history=dict(payload=h,payload_sha256=digest(h))
                    request.write_text(canonical(tagged(dict(**ef.anchor,expected_head=amended["row_hash"],review_inputs=dict(record_id=ef.risk["record_id"],htf_history=history)))),encoding="utf-8")
                    hs=ui.save_m1_path(request)
                    sel.write_text(canonical(dict(selection=selection_request(hs),expanded_liquidity_id=None,expanded_poi_id=None)),encoding="utf-8")
                    with ObserverStore(ef.parent,**CFG) as obs,M1EvidenceStore(ef.path,obs) as st:before=st.history()
                    expanded=ui.load_m1_poi(sel,True)
                    assert expanded["history_sha256"]==history["payload_sha256"] and expanded["expanded_episodes"] is None
                    dest=p/"m1-poi-expanded.json"
                    assert ui.export_m1_poi_path(dest)==expanded and loads(dest.read_text(encoding="utf-8"))==expanded
                    with ObserverStore(ef.parent,**CFG) as obs,M1EvidenceStore(ef.path,obs) as st:assert st.history()==before
                    print("M1 POI local and expanded native UI PASS",flush=True)



                finally:ef.doCleanups()
                from test_fede_october_bound_management412 import packet as october_packet
                from fede_october_dossier413 import OctoberStore
                august_before=j.list_records()
                octdb=p/"october.sqlite3";assert ui.load_october_path(octdb,create=True)==[]
                req=p/"october-request.json";req.write_text(canonical(dict(dossier_id="october-1",expected_head=None,request=october_packet())),encoding="utf-8")
                october=ui.save_october_path(req);assert ui.show_october()==october
                archive=p/"october-backup.json"
                with patch("fede_integrated_journal_ui.filedialog.asksaveasfilename",return_value=str(archive)):om=ui.backup_october()
                with patch("fede_integrated_journal_ui.filedialog.askopenfilename",return_value=str(archive)):assert ui.verify_october()==om
                restored=p/"october-restored.sqlite3"
                with patch("fede_integrated_journal_ui.filedialog.askopenfilename",return_value=str(archive)),patch("fede_integrated_journal_ui.filedialog.asksaveasfilename",return_value=str(restored)):assert ui.restore_october()==om
                assert ui.show_october()==october
                exported=p/"october-export.json"
                with patch("fede_integrated_journal_ui.filedialog.asksaveasfilename",return_value=str(exported)):assert ui.export_october()==october
                assert loads(exported.read_text(encoding="utf-8"))==october
                with OctoberStore(octdb) as store:assert store.history()==[october]
                assert j.list_records()==august_before
                from test_fede_m2_dossier417 import request as m2_request
                from fede_m2_dossier417 import M2Store
                panel=ui.m2_panel;db2=p/"m2.sqlite3";assert panel.load_path(db2,create=True)==[]
                rq2=p/"m2-request.json";rq2.write_text(canonical(dict(dossier_id="m2-1",expected_head=None,request=m2_request())),encoding="utf-8")
                m2=panel.save_path(rq2);assert panel.show()==m2
                ck2=panel.source_list();assert len(ck2["conditions"])==9 and not ck2["source_model_certified"]
                m2archive=p/"m2-archive.json"
                with patch("fede_m2_dossier_panel.filedialog.asksaveasfilename",return_value=str(m2archive)):am2=panel.backup()
                with patch("fede_m2_dossier_panel.filedialog.askopenfilename",return_value=str(m2archive)):assert panel.verify()==am2
                m2restore=p/"m2-restored.sqlite3"
                with patch("fede_m2_dossier_panel.filedialog.askopenfilename",return_value=str(m2archive)),patch("fede_m2_dossier_panel.filedialog.asksaveasfilename",return_value=str(m2restore)):assert panel.restore()==am2
                assert panel.show()==m2
                with OctoberStore(octdb) as store:assert store.history()==[october]
                assert j.list_records()==august_before
                from test_fede_m3_dossier420 import request as m3_request
                from fede_m3_dossier420 import M3Store
                panel=ui.m3_panel;db3=p/"m3.sqlite3";assert panel.load_path(db3,create=True)==[]
                rq3=p/"m3-request.json";rq3.write_text(canonical(dict(dossier_id="m3-1",expected_head=None,request=m3_request())),encoding="utf-8")
                m3=panel.save_path(rq3);assert panel.show()==m3
                ck3=panel.source_list();assert len(ck3["conditions"])==7 and not ck3["data"]["trigger_present"]
                assert "native_30s_prefix_unavailable" in ck3["geometry_blockers"]
                exp3=p/"m3-list.json"
                with patch("fede_m2_dossier_panel.filedialog.asksaveasfilename",return_value=str(exp3)):assert panel.export_list()==ck3
                m3archive=p/"m3-archive.json"
                with patch("fede_m2_dossier_panel.filedialog.asksaveasfilename",return_value=str(m3archive)):am3=panel.backup()
                with patch("fede_m2_dossier_panel.filedialog.askopenfilename",return_value=str(m3archive)):assert panel.verify()==am3
                m3restore=p/"m3-restored.sqlite3"
                with patch("fede_m2_dossier_panel.filedialog.askopenfilename",return_value=str(m3archive)),patch("fede_m2_dossier_panel.filedialog.asksaveasfilename",return_value=str(m3restore)):assert panel.restore()==am3
                assert panel.show()==m3
                with M2Store(db2) as store:assert store.history()==[m2]
                with OctoberStore(octdb) as store:assert store.history()==[october]
                assert j.list_records()==august_before
                from test_fede_august_session_review422 import context as session_context
                sp=ui.august_session_panel
                manifest=p/"session.json"
                qsession=dict(ledger=session_context(m3["request"]),
                    dossiers=dict(M1=None,M2=None,M3=dict(database=db3.name,row_hash=m3["row_hash"])))
                manifest.write_text(json.dumps(qsession,default=lambda x:x.isoformat()),encoding="utf-8")
                sr=sp.load_path(manifest)
                assert "M3:geometry_blockers:native_30s_prefix_unavailable" in sr["blockers"]
                assert sp.summary()["selected_model"] is None and sp.detail()==sr
                session_out=p/"session-export.json"
                assert sp.export_path(session_out)==sr and loads(session_out.read_text(encoding="utf-8"))==sr
                # Exercise the actual integrated panel with independently verified manifests.
                missing=sp.show_m3_diagnostic()
                assert missing["status"]=="missing" and missing["m3"]["lifecycle"] is None
                missing_path=p/"m3-missing-diagnostic.json"
                assert sp.export_m3_diagnostic_path(missing_path)==missing
                from test_fede_august_session_m1_diagnostic505 import ReceiptTests
                from test_fede_august_session_m2_diagnostic504 import DiagnosticTests as M2Tests
                from test_fede_august_session_m3_diagnostic507 import synthetic_requests,make_manifest
                def exercise(manifest_dir,packet,show,export,model,check):
                    path=manifest_dir/"integrated-session.json"
                    path.write_text(canonical(packet),encoding="utf-8")
                    parent=sp.load_path(path);result=show()
                    assert result["parent_session_sha256"]==parent["review_sha256"]
                    assert not result["execution_authorized"]
                    check(result)
                    dest=manifest_dir/("integrated-"+model+".json")
                    assert export(dest)==result and loads(dest.read_text(encoding="utf-8"))==result
                    sp.refresh()
                    try:export(manifest_dir/"stale.json")
                    except ValueError:pass
                    else:raise AssertionError("Export after refresh")
                    assert not (manifest_dir/"stale.json").exists()
                ReceiptTests.setUpClass()
                try:
                    def m1_check(r):
                        assert r["m1"]["receipt_delay_seconds"]==3
                        assert not r["m1"]["declared_transitions"][-1]["anchor_received_by_event"]
                    exercise(ReceiptTests.p,ReceiptTests.manifest,sp.show_m1_diagnostic,sp.export_m1_diagnostic_path,"m1",m1_check)
                finally:ReceiptTests.tearDownClass()
                mf=M2Tests();mf.setUp()
                try:
                    def m2_check(r):
                        assert r["m2"]["lifecycle"]["first_inversion_close"]==r["cut"]
                    exercise(mf.p,mf.manifest,sp.show_diagnostic,sp.export_diagnostic_path,"m2",m2_check)
                finally:mf.doCleanups()
                for version,packet in synthetic_requests():
                    d3=p/("m3-synthetic-"+str(version));d3.mkdir()
                    manifest3,_=make_manifest(d3,packet)
                    def m3_check(r):
                        assert r["status"]=="synthetic" and r["m3"]["lifecycle"] is not None
                        assert "synthetic_data_only" in r["m3"]["geometry_blockers"]
                        assert r["m3"]["review_format"].endswith("/v"+str(version))
                    exercise(d3,manifest3,sp.show_m3_diagnostic,sp.export_m3_diagnostic_path,"m3",m3_check)
                print("Integrated M1/M2 and M3 v1/v2 plus missing-tape diagnostics PASS",flush=True)
                sp.load_path(manifest)
                qsession["dossiers"]["M3"]["row_hash"]="foreign"
                manifest.write_text(json.dumps(qsession,default=lambda x:x.isoformat()),encoding="utf-8")
                try:sp.export_path(p/"invalid-export.json");raise AssertionError("Foreign row accepted")
                except ValueError:pass
                assert sp.result is None and not (p/"invalid-export.json").exists()
                with M3Store(db3) as store:assert store.history()==[m3]
                with M2Store(db2) as store:assert store.history()==[m2]
                with OctoberStore(octdb) as store:assert store.history()==[october]
                assert j.list_records()==august_before
                from fede_october_full_context459 import fixture as full_fixture,FullContextStore
                from fede_october_full_panel460 import MODULES
                panel=ui.full_october_panel;db=p/"full-october.sqlite3"
                assert panel.load_path(db,create=True)==[]
                rq=p/"full-october-request.json";rq.write_text(canonical(dict(dossier_id="full",expected_head=None,request=full_fixture())),encoding="utf-8")
                full=panel.save_path(rq)
                for mode in MODULES:
                    panel.mode.set(mode);assert panel.show()==full
                from fede_october_diagnostic_views496 import verify as verify_diagnostics
                diag=p/"full-diagnostics.json"
                diagnostic=panel.export_diagnostics_path(diag)
                assert verify_diagnostics(full,loads(diag.read_text(encoding="utf-8")))
                assert diagnostic["parent_row_hash"]==full["row_hash"]
                dest=p/"full-export.json";assert panel.export_path(dest)==full
                assert loads(dest.read_text(encoding="utf-8"))==full
                archive=p/"full-backup.json"
                with patch("fede_october_full_panel460.filedialog.asksaveasfilename",return_value=str(archive)):fm=panel.backup()
                with patch("fede_october_full_panel460.filedialog.askopenfilename",return_value=str(archive)):assert panel.verify()==fm
                dest=p/"full-restored.sqlite3"
                with patch("fede_october_full_panel460.filedialog.askopenfilename",return_value=str(archive)),patch("fede_october_full_panel460.filedialog.asksaveasfilename",return_value=str(dest)):assert panel.restore()==fm
                assert panel.show()==full
                try:panel.load_path(octdb);raise AssertionError("Legacy DB accepted")
                except ValueError:pass
                assert panel.path is None and panel.selected_hash is None
                panel.load_path(dest);panel.choice.set("foreign")
                try:panel.export_path(p/"foreign-export.json");raise AssertionError("Foreign export accepted")
                except ValueError:pass
                assert not (p/"foreign-export.json").exists()
                with FullContextStore(db) as st:assert st.history()==[full]
                with OctoberStore(octdb) as st:assert st.history()==[october]
                assert j.list_records()==august_before
                print("Integrated native Tk smoke PASS",tk.TkVersion,flush=True)
            finally:root.destroy()
if __name__=="__main__":main()

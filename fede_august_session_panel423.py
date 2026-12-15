"""Native read-only logical August session review panel."""
from pathlib import Path
import tkinter as tk
from tkinter import ttk,filedialog
from fede_august_session_review422 import run_request
from fede_october_dossier413 import read_json
from fede_local_journal_store import canonical,digest
from fede_local_journal_backup import write_new

class AugustSessionPanel:
    def __init__(self,ui):
        self.ui=ui;self.path=None;self.result=None;self.complete_result=None;self.request_digest=None
        self.diagnostic=None;self.m1_diagnostic=None;self.m3_diagnostic=None;self.path_diagnostic=None
        page=ttk.Frame(ui.tabs,padding=10);ui.tabs.add(page,text="Revision conjunta")
        ttk.Label(page,text="Agosto M1 / M2 / M3: presupuesto y expedientes del mismo corte. Sin ejecucion.").pack(anchor="w")
        self.status=tk.StringVar(ui.root,value="Importe una solicitud JSON local.")
        ttk.Label(page,textvariable=self.status,wraplength=850).pack(anchor="w",pady=4)
        self.page=page;self.buttons={}
        for actions in (
            (("Importar solicitud",self.load),("Revalidar",self.refresh),("Resumen",self.summary),("Detalle",self.detail),("Exportar verificado",self.export),("Exportar completo",self.export_complete)),
            (("IFVG M1",self.show_m1_diagnostic),("Exportar IFVG M1",self.export_m1_diagnostic),("IFVG M2",self.show_diagnostic),("Exportar IFVG M2",self.export_diagnostic),("IFVG M3",self.show_m3_diagnostic),("Exportar IFVG M3",self.export_m3_diagnostic)),
            (("Recorridos FVG",self.show_path_diagnostic),("Exportar recorridos",self.export_path_diagnostic))):
            a=ttk.Frame(page);a.pack(fill="x",pady=3)
            for col in range(3):a.columnconfigure(col,weight=1,uniform="action")
            for i,(label,fn) in enumerate(actions):
                button=ttk.Button(a,text=label,command=lambda f=fn:ui.attempt(f))
                button.grid(row=i//3,column=i%3,sticky="ew",padx=3,pady=2)
                self.buttons[label]=button
        self.output=ui.text_panel(page,readonly=True)
        AugustSessionPanel._sync_controls(self)
    def _sync_controls(self):
        # Keep logical callback guards as well: the widget state is not a trust boundary.
        valid=self.result is not None
        diagnostics={"Exportar IFVG M1":self.m1_diagnostic,"Exportar IFVG M2":self.diagnostic,
            "Exportar IFVG M3":self.m3_diagnostic,"Exportar recorridos":getattr(self,"path_diagnostic",None)}
        for label,button in getattr(self,"buttons",{}).items():
            enabled=(True if label=="Importar solicitud" else self.path is not None if label=="Revalidar"
                else valid and (label not in diagnostics or diagnostics[label] is not None))
            button.state(["!disabled"] if enabled else ["disabled"])
    def invalidate(self,message):
        self.result=None;self.complete_result=None;self.request_digest=None
        self.diagnostic=None;self.m1_diagnostic=None;self.m3_diagnostic=None;self.path_diagnostic=None;self.status.set(message);self.ui.put(self.output,"");AugustSessionPanel._sync_controls(self)
    def require(self):
        if self.result is None:raise ValueError("No hay revision conjunta vigente")
        return self.result
    def display(self,value):
        import json
        self.ui.put(self.output,json.dumps(value,indent=2,ensure_ascii=False));return value
    def load_path(self,path):
        self.path=None;self.invalidate("Solicitud sin validar.")
        try:
            p=Path(path).resolve()
            self.path=p
            request=read_json(p)
            has_complete_inputs=bool({"position_lifecycle","scenario_adjudications"}&set(request))
            r=run_request(request,base_dir=p.parent,include_complete=has_complete_inputs)
            self.request_digest=digest(request)
            if has_complete_inputs:
                self.complete_result=r
                self.result=r["session_review"]
            else:
                self.complete_result=None
                self.result=r
            r=self.result
            self.status.set("Corte "+r["cut"]+" | "+r["session"]+" | "+str(len(r["blockers"]))+" bloqueos | Sin seleccion automatica")
            self.summary();AugustSessionPanel._sync_controls(self)
        except BaseException:
            self.invalidate("Revision no valida; exportacion deshabilitada.");raise
        return r
    def load(self):
        p=filedialog.askopenfilename(parent=self.ui.root,filetypes=[("JSON","*.json")])
        if p:return self.load_path(p)
    def refresh(self):
        if self.path is None:raise ValueError("Importe una solicitud")
        return self.load_path(self.path)
    def summary(self):
        r=self.require();b=r["budget_review"]
        models={}
        for m,c in r["cases"].items():
            models[m]=dict(state=b["ledger"]["model_states"][m],dossier=None if c is None else c["row_hash"],
                conditions=None if c is None else c["conditions"],
                manual_blockers=None if c is None else c["manual_blockers"],
                geometry_blockers=None if c is None else c["geometry_blockers"],
                economic_blockers=None if c is None else c["economic_blockers"])
            if c is not None and "poi_selection" in c:
                bound=c["poi_selection"];v=bound["review"]
                summary=dict(status=bound["status"],scope=bound["scope"],review_sha256=bound["review_sha256"],
                    parent_declaration_sha256=bound["parent_declaration_sha256"],
                    source_selection_confirmed=False,declared_selection_clock_authenticated=False)
                if m=="M3":
                    summary.update(completed_minute_cut=v["completed_minute_cut"],
                        liquidity_selection_at=v["liquidity"]["selection_at"],
                        roles={k:dict(selection_at=x["selection_at"],zone_id=x["zone"]["id"])
                            for k,x in v["role_review"]["roles"].items()},
                        role_blockers=v["role_review"]["blockers"],
                        destination_unreached_at_minute_cut=v["role_review"]["roles"]["destination"]["zone"]["unreached_ahead"],
                        destination_unreached_at_decision=v["observation_at_decision"]["destination"]["unreached_ahead"])
                else:
                    summary.update(selection_at=v["selection_at"],
                        liquidity_id=v["at_selection"]["liquidity"]["reference_id"],
                        poi_id=v["at_selection"]["poi"]["reference_id"],
                        first_observation_chronology=v["first_observation_chronology"])
                models[m]["poi_selection"]=summary
        return self.display(dict(cut=r["cut"],session=r["session"],budget_mode=b["budget_mode"],
            budget_status=b["applicable_budget_status"],models=models,blockers=r["blockers"],
            comparison_ready=r["comparison_ready"],selected_model=None,execution_authorized=False,
            atomic_cross_store_snapshot=False,review_sha256=r["review_sha256"],
            position_lifecycle=self.position_lifecycle_summary(),
            scenario_precedence=self.scenario_precedence_summary(),
            **({"market_consistency":r["market_consistency"]} if "market_consistency" in r else {})))
    def position_lifecycle_summary(self):
        if self.complete_result is None:return None
        item=self.complete_result.get("position_lifecycle")
        if item is None:return None
        q=item["review"]
        return dict(model=item["model"],opportunity_id=item["opportunity_id"],
            dossier_row_hash=item["dossier_row_hash"],entry_reported=q["entry_reported"],
            ledger_execution_linked=q["ledger_execution_linked"],
            later_ledger_budget=q["later_ledger_budget"],
            reported_remaining_contracts=q["reported_remaining_contracts"],
            closure_reason_reported=q["closure_reason_reported"],blockers=q["blockers"],
            broker_execution_authenticated=False,execution_authorized=False)
    def scenario_precedence_summary(self):
        if self.complete_result is None:return None
        item=self.complete_result.get("scenario_precedence")
        if item is None:return None
        q=item["review"]
        return dict(status=q["status"],opportunity_states=q["opportunity_states"],
            trade_already_taken=q["trade_already_taken"],day_conditions_good=q["day_conditions_good"],
            selected_scenario_for_manual_review=q["selected_scenario_for_manual_review"],
            missed_earlier_opportunities=q["missed_earlier_opportunities"],
            m3_no_entry_fallback_satisfied=q["m3_no_entry_fallback_satisfied"],
            m3_after_missed_requires_adjudication=q["m3_after_missed_requires_adjudication"],
            execution_authorized=False,**({"position_budget_crosscheck":item["position_budget_crosscheck"]}
                if "position_budget_crosscheck" in item else {}))

    def detail(self):
        self.require()
        return self.display(self.complete_result if self.complete_result is not None else self.result)
    def _replay_diagnostic(self,derive,expected=None):
        parent=self.require()
        try:
            request=read_json(self.path)
            if self.request_digest is None or digest(request)!=self.request_digest:
                raise ValueError("La solicitud cambio; reimporte antes de continuar")
            r=derive(request,self.path.parent)
            if r["parent_session_sha256"]!=parent["review_sha256"]:
                raise ValueError("La revision cambio; revalide")
            if expected is not None and r!=expected:
                raise ValueError("Diagnostic replay mismatch")
        except Exception:
            self.invalidate("Diagnostico no vigente; revalide antes de continuar.")
            raise
        return r

    def show_path_diagnostic(self):
        from fede_august_session_objective_paths import derive
        r=AugustSessionPanel._replay_diagnostic(self,derive)
        self.path_diagnostic=r
        AugustSessionPanel._sync_controls(self)
        return self.display(r)
    def export_path_diagnostic_path(self,dest):
        from fede_august_session_objective_paths import derive
        if getattr(self,"path_diagnostic",None) is None:raise ValueError("Visualice recorridos antes de exportar")
        r=AugustSessionPanel._replay_diagnostic(self,derive,self.path_diagnostic)
        write_new(dest,canonical(r).encode("utf-8"));return r
    def export_path_diagnostic(self):
        if getattr(self,"path_diagnostic",None) is None:raise ValueError("Visualice recorridos antes de exportar")
        p=filedialog.asksaveasfilename(parent=self.ui.root,defaultextension=".json")
        if p:return self.export_path_diagnostic_path(p)
    def show_m1_diagnostic(self):
        from fede_august_session_m1_diagnostic505 import derive
        r=AugustSessionPanel._replay_diagnostic(self,derive)
        self.m1_diagnostic=r
        AugustSessionPanel._sync_controls(self)
        return self.display(r)
    def export_m1_diagnostic_path(self,dest):
        from fede_august_session_m1_diagnostic505 import derive
        if self.m1_diagnostic is None:raise ValueError("Visualice IFVG M1 antes de exportar")
        r=AugustSessionPanel._replay_diagnostic(self,derive,self.m1_diagnostic)
        write_new(dest,canonical(r).encode("utf-8"));return r
    def export_m1_diagnostic(self):
        if self.m1_diagnostic is None:raise ValueError("Visualice IFVG M1 antes de exportar")
        p=filedialog.asksaveasfilename(parent=self.ui.root,defaultextension=".json")
        if p:return self.export_m1_diagnostic_path(p)
    def show_m3_diagnostic(self):
        from fede_august_session_m3_diagnostic507 import derive
        r=AugustSessionPanel._replay_diagnostic(self,derive)
        self.m3_diagnostic=r
        AugustSessionPanel._sync_controls(self)
        return self.display(r)
    def export_m3_diagnostic_path(self,dest):
        from fede_august_session_m3_diagnostic507 import derive
        if self.m3_diagnostic is None:raise ValueError("Visualice IFVG M3 antes de exportar")
        r=AugustSessionPanel._replay_diagnostic(self,derive,self.m3_diagnostic)
        write_new(dest,canonical(r).encode("utf-8"));return r
    def export_m3_diagnostic(self):
        if self.m3_diagnostic is None:raise ValueError("Visualice IFVG M3 antes de exportar")
        p=filedialog.asksaveasfilename(parent=self.ui.root,defaultextension=".json")
        if p:return self.export_m3_diagnostic_path(p)
    def show_diagnostic(self):
        from fede_august_session_m2_diagnostic504 import derive
        r=AugustSessionPanel._replay_diagnostic(self,derive)
        self.diagnostic=r
        AugustSessionPanel._sync_controls(self)
        return self.display(r)
    def export_diagnostic_path(self,dest):
        from fede_august_session_m2_diagnostic504 import derive
        if self.diagnostic is None:raise ValueError("Visualice IFVG M2 antes de exportar")
        r=AugustSessionPanel._replay_diagnostic(self,derive,self.diagnostic)
        write_new(dest,canonical(r).encode("utf-8"));return r
    def export_diagnostic(self):
        if self.diagnostic is None:raise ValueError("Visualice IFVG M2 antes de exportar")
        p=filedialog.asksaveasfilename(parent=self.ui.root,defaultextension=".json")
        if p:return self.export_diagnostic_path(p)
    def export_path(self,dest):
        old=self.require()
        try:
            request=read_json(self.path)
            if self.request_digest is None or digest(request)!=self.request_digest:
                raise ValueError("La solicitud cambio; reimporte antes de exportar")
            complete=self.complete_result is not None
            replay=run_request(request,base_dir=self.path.parent,include_complete=complete)
            current=replay["session_review"] if complete else replay
            if current!=old or (complete and replay!=self.complete_result):
                raise ValueError("La revision cambio; revalide antes de exportar")
        except Exception:
            self.invalidate("Revision no vigente; revalide antes de exportar.")
            raise
        write_new(dest,canonical(current).encode("utf-8"));return current
    def export_complete_path(self,dest):
        old=self.require()
        try:
            request=read_json(self.path)
            changed=self.request_digest is None or digest(request)!=self.request_digest
        except Exception:
            self.invalidate("Solicitud ilegible o no valida; reimporte antes de exportar.")
            raise
        if changed:
            self.invalidate("La solicitud cambio; reimporte antes de exportar.")
            raise ValueError("La solicitud cambio; reimporte antes de exportar")
        try:
            current=run_request(request,base_dir=self.path.parent,include_complete=True)
            changed=current["session_review"]!=old or (self.complete_result is not None and current!=self.complete_result)
        except Exception:
            self.invalidate("Revision no valida; revalide antes de exportar.")
            raise
        if changed:
            self.invalidate("Revision cambio; revalide antes de exportar.")
            raise ValueError("La revision cambio; revalide antes de exportar")
        write_new(dest,canonical(current).encode("utf-8"));return current
    def export_complete(self):
        self.require()
        p=filedialog.asksaveasfilename(parent=self.ui.root,defaultextension=".json")
        if p:return self.export_complete_path(p)
    def export(self):
        self.require()
        p=filedialog.asksaveasfilename(parent=self.ui.root,defaultextension=".json")
        if p:return self.export_path(p)

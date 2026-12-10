"""Chart journal extension: retrospective error and actual/ideal review."""
import argparse,json
from datetime import date,datetime,timezone
from pathlib import Path
import tkinter as tk
from tkinter import ttk,filedialog
from fede_local_chart_journal_ui import ChartJournalUI,ChartAssets,DEFAULT_ROOT,JOURNAL_DB,OPP_DB
from fede_local_journal_store import JournalStore
from fede_local_opportunity_store import OpportunityStore
from fede_local_journal_ui import pretty,strict_json
from fede_journal_recurring_errors import summarize
from fede_journal_actual_ideal import bind,compare,ORIGINS
from fede_2026_source_schedule import NY

MAX_LINK_BYTES=256*1024

def actual_choices(store):
    result={}
    for row in store.list_records():
        r=row["review"]
        for t in r["supplied_trade_reviews"]:
            label=f'{r["journal_date_ny"]} | {r["session"]} | {t["trade_id"]} | rev {row["revision"]}'
            if label in result:raise ValueError("Ambiguous actual display label")
            result[label]=dict(day=date.fromisoformat(r["journal_date_ny"]),session=r["session"],
                trade_id=t["trade_id"],journal_revision=row["revision"],row_hash=row["row_hash"])
    return result

def ideal_choices(store,actual):
    result={}
    for origin in ORIGINS:
        for row in store.list_records(origin=origin):
            r=row["review"]
            if (r["disposition"]!="ideal_counterfactual" or r["source_date"]!=actual["day"].isoformat()
                or r["session"]!=actual["session"]):continue
            label=f'{origin} | {r["opportunity_id"]} | rev {row["revision"]}'
            if label in result:raise ValueError("Ambiguous ideal display label")
            result[label]=dict(origin=origin,opportunity_id=r["opportunity_id"],ideal_revision=row["revision"],row_hash=row["row_hash"])
    return result

def bind_selected(journal,opportunities,actual,ideal,*,known_at,evidence_ref,reason):
    a={k:v for k,v in actual.items() if k!="row_hash"};b={k:v for k,v in ideal.items() if k!="row_hash"}
    link=bind(journal,opportunities,**a,**b,known_at=known_at,evidence_ref=evidence_ref,reason=reason)
    p=link["payload"]
    if p["actual"]["row_hash"]!=actual["row_hash"] or p["ideal"]["row_hash"]!=ideal["row_hash"]:
        raise ValueError("Selected revision changed; refresh choices")
    return compare(journal,opportunities,link=link,as_of=known_at)

def write_link(path,link):
    with Path(path).open("x",encoding="utf-8") as f:f.write(pretty(link)+chr(10))

def read_link(path):
    with Path(path).open("rb") as f:raw=f.read(MAX_LINK_BYTES+1)
    if len(raw)>MAX_LINK_BYTES:raise ValueError("Link file too large")
    return strict_json(raw.decode("utf-8"))

class ReviewJournalUI(ChartJournalUI):
    def __init__(self,root,store,assets,opportunities):
        super().__init__(root,store,assets)
        self.opportunities=opportunities
        self.actuals={};self.ideals={};self.last_comparison=None
        self.install_error_tab();self.install_compare_tab()
    def install_error_tab(self):
        page=ttk.Frame(self.tabs,padding=10);self.tabs.add(page,text="Errores recurrentes")
        ttk.Label(page,text="Solo revisiones guardadas. Etiquetas exactas; recurrencia = dos o mas fechas distintas.").pack(anchor="w")
        f=ttk.Frame(page);f.pack(fill="x",pady=5)
        today=datetime.now(NY).date()
        self.error_vars={k:tk.StringVar(self.root,value=v) for k,v in
            (("start",today.replace(day=1).isoformat()),("end",today.isoformat()),("sessions","NY_AM,ASIA_PM"))}
        for i,(k,label) in enumerate((("start","Desde"),("end","Hasta"),("sessions","Sesiones (coma)"))):
            ttk.Label(f,text=label).grid(row=0,column=i*2,padx=3)
            ttk.Entry(f,textvariable=self.error_vars[k],width=22).grid(row=0,column=i*2+1,padx=3)
        ttk.Button(f,text="Consultar",command=lambda:self.attempt(self.run_errors)).grid(row=1,column=0,columnspan=2,sticky="w",pady=5)
        self.error_summary=ttk.Label(page,text="Sin consulta.");self.error_summary.pack(anchor="w")
        frame=ttk.Frame(page);frame.pack(fill="both",expand=True,pady=5)
        self.error_tree=ttk.Treeview(frame,columns=("tag","keys","dates","repeat","notes"),show="headings",height=9)
        for k,l,w in (("tag","Etiqueta",260),("keys","Registros",90),("dates","Fechas",80),("repeat","Recurrente",100),("notes","Con nota",90)):
            self.error_tree.heading(k,text=l);self.error_tree.column(k,width=w)
        self.error_tree.grid(row=0,column=0,sticky="nsew")
        bar=ttk.Scrollbar(frame,orient="vertical",command=self.error_tree.yview);bar.grid(row=0,column=1,sticky="ns")
        self.error_tree.configure(yscrollcommand=bar.set);frame.columnconfigure(0,weight=1);frame.rowconfigure(0,weight=1)
        self.error_detail=self.text_panel(page,readonly=True)
    def run_errors(self):
        self.error_tree.delete(*self.error_tree.get_children());self.put(self.error_detail,"")
        self.error_summary.configure(text="Sin resultado valido.")
        v={k:x.get() for k,x in self.error_vars.items()}
        r=summarize(self.store,start=date.fromisoformat(v["start"]),end=date.fromisoformat(v["end"]),
            sessions=[x.strip() for x in v["sessions"].split(",")])
        p=r["payload"]
        for e in p["tags"]:
            self.error_tree.insert("","end",values=(e["tag"],e["journal_keys"],e["distinct_dates"],
                "Si" if e["recurring_across_dates"] else "No",e["keys_with_correction_note"]))
        self.error_summary.configure(text=f'Registros: {p["selected_keys"]} | Sin evaluar: {p["unassessed_keys"]} | Lista vacia: {p["explicitly_empty_keys"]} | Etiquetados: {p["tagged_keys"]}')
        self.put(self.error_detail,pretty(r))
        return r
    def install_compare_tab(self):
        page=ttk.Frame(self.tabs,padding=10);self.tabs.add(page,text="Real e ideal")
        ttk.Label(page,text="Registros guardados, no autenticados. El ideal no tiene P&L ni R realizado.").pack(anchor="w")
        f=ttk.Frame(page);f.pack(fill="x",pady=5);f.columnconfigure(1,weight=1)
        self.compare_vars={k:tk.StringVar(self.root) for k in ("actual","ideal","reason","evidence")}
        for i,(k,label) in enumerate((("actual","Operacion aportada"),("ideal","Escenario ideal"),("reason","Motivo del vinculo"),("evidence","Referencia de evidencia"))):
            ttk.Label(f,text=label).grid(row=i,column=0,sticky="w",padx=4,pady=2)
            w=ttk.Combobox(f,textvariable=self.compare_vars[k],state="readonly") if k in ("actual","ideal") else ttk.Entry(f,textvariable=self.compare_vars[k])
            w.grid(row=i,column=1,sticky="ew",pady=2)
            if k=="actual":self.actual_box=w;w.bind("<<ComboboxSelected>>",lambda e:self.attempt(self.refresh_ideals))
            if k=="ideal":self.ideal_box=w
        actions=ttk.Frame(page);actions.pack(fill="x",pady=5)
        for label,fn in (("Actualizar registros",self.refresh_actuals),("Vincular y revisar",self.run_comparison),
            ("Exportar vinculo",self.export_link),("Abrir vinculo",self.open_link)):
            ttk.Button(actions,text=label,command=lambda f=fn:self.attempt(f)).pack(side="left",padx=3)
        self.comparison_text=self.text_panel(page,readonly=True)
        for v in self.compare_vars.values():v.trace_add("write",self.invalidate_comparison)
    def invalidate_comparison(self,*args):
        self.last_comparison=None
        self.put(self.comparison_text,"Sin comparacion vigente. Seleccione y revise registros guardados.")
    def refresh_actuals(self):
        self.actuals={};self.ideals={};self.actual_box.configure(values=[]);self.ideal_box.configure(values=[])
        self.compare_vars["actual"].set("");self.compare_vars["ideal"].set("")
        self.actuals=actual_choices(self.store);self.actual_box.configure(values=list(self.actuals))
    def refresh_ideals(self):
        self.ideals={};self.ideal_box.configure(values=[]);self.compare_vars["ideal"].set("")
        a=self.actuals[self.compare_vars["actual"].get()]
        self.ideals=ideal_choices(self.opportunities,a);self.ideal_box.configure(values=list(self.ideals))
    def run_comparison(self):
        self.invalidate_comparison()
        a=self.actuals[self.compare_vars["actual"].get()];b=self.ideals[self.compare_vars["ideal"].get()]
        r=bind_selected(self.store,self.opportunities,a,b,known_at=datetime.now(timezone.utc),
            reason=self.compare_vars["reason"].get(),evidence_ref=self.compare_vars["evidence"].get())
        self.show_comparison(r);return r
    def show_comparison(self,r):
        self.last_comparison=r
        p=r["payload"];a=p["actual_supplied"];b=p["ideal_counterfactual"]
        text=("OPERACION APORTADA (no autenticada)"+chr(10)+
            f'R realizado: {a["realized_net_R_on_supplied_initial_risk"]} | Neto cerrado USD: {a["closed_net_usd"]}'+chr(10)*2+
            "IDEAL HIPOTETICO (sin resultado realizado)"+chr(10)+
            f'RRR declarado: {b["reported_rrr"]} | RRR planificado: {b["planned_rrr"]}'+chr(10)*2+
            "El vinculo es una afirmacion manual, no prueba del mismo setup ni mejora de rendimiento."+chr(10)*2+pretty(r))
        self.put(self.comparison_text,text)
    def export_link(self):
        if self.last_comparison is None:raise ValueError("Revise un vinculo primero")
        path=filedialog.asksaveasfilename(parent=self.root,defaultextension=".json",filetypes=[("JSON","*.json")])
        if path:write_link(path,self.last_comparison["payload"]["link"])
    def open_link(self):
        self.invalidate_comparison()
        path=filedialog.askopenfilename(parent=self.root,filetypes=[("JSON","*.json")])
        if path:self.show_comparison(compare(self.store,self.opportunities,link=read_link(path),as_of=datetime.now(timezone.utc)))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--journal",type=Path,default=JOURNAL_DB);p.add_argument("--opportunities",type=Path,default=OPP_DB)
    p.add_argument("--assets",type=Path,default=DEFAULT_ROOT)
    a=p.parse_args()
    if not a.journal.is_file() or not a.opportunities.is_file():p.error("Existing journal and opportunity databases required")
    with JournalStore(a.journal) as j,OpportunityStore(a.opportunities) as o:
        root=tk.Tk();ReviewJournalUI(root,j,ChartAssets(a.assets),o);root.mainloop()

if __name__=="__main__":main()

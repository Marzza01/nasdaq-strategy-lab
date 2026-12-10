"""Offline Day33 opportunity editor; no trade or broker integration."""
import argparse,json,sqlite3
from datetime import datetime,timezone
from hashlib import sha256
from pathlib import Path
import tkinter as tk
from tkinter import ttk,messagebox
from fede_local_journal_ui import pretty,strict_json,JournalUI
from fede_local_opportunity_store import OpportunityStore,DEFAULT_DB,decode,verified_payload,key
from fede_day33_opportunity_review import FIELDS,ORIGINS,DISPOSITIONS
from fede_2026_asia_pm_candidates import ROOT

PUBLIC=ROOT/"reports/fede_local_opportunity_ui_2026-12-09.json"
STRUCTURED={"planned_rrr","confluences","after_chart_refs","ideal_chart_refs","trigger_review"}
LABELS=dict(zip(FIELDS,("Calificacion","RRR declarado","Interpretacion RRR","Riesgo/recompensa planificados",
 "Riesgo % declarado","Resultado declarado","Hora mostrada HH:MM","Evento ISO con zona","Bias",
 "Confluencias","Analisis","Correcciones","Estado emocional","Motivo de abstencion","Trade ideal",
 "Graficos posteriores","Graficos ideales","Revision del trigger")))
HINTS={"planned_rrr":'{"risk":"1","reward":"3"}',"confluences":'["IFVG","SMT"]',
 "after_chart_refs":'{"1m_3m":[],"5m":[],"15m":[],"1h_4h":[],"1d":[]}',
 "ideal_chart_refs":'["referencia"]',"trigger_review":'{"state":"unresolved","notes":"..."}',
 "rrr_interpretation":"unknown / planned_reported / retrospective_reported / realized_reported",
 "reported_outcome":"win / loss / breakeven / none / unknown",
 "bias":"bullish / bearish / neutral / unclear"}

def blank(origin,oid,as_of):
    key(origin,oid)
    return {"day":"","session":"","opportunity_id":oid,"as_of":as_of.isoformat(),
      "origin":{"value":origin,"available_at":"","evidence_ref":""},
      "disposition":{"value":"unresolved","available_at":"","evidence_ref":""},"fields":{}}

def envelope(value,at,ref,*,required=False):
    if value=="":
        if required or at.strip() or ref.strip():raise ValueError("Valor y evidencia requeridos juntos")
        return None
    if not at.strip() or not ref.strip():raise ValueError("Fecha de disponibilidad y referencia requeridas")
    return {"value":value,"available_at":at.strip(),"evidence_ref":ref}

def form_raw(meta,entries,previous=None):
    origin=meta["origin"];oid=meta["opportunity_id"]
    key(origin,oid)
    raw={"day":meta["day"].strip(),"session":meta["session"],"opportunity_id":oid,
       "as_of":meta["as_of"].strip(),
       "origin":envelope(origin,meta["origin_at"],meta["origin_ref"],required=True),
       "disposition":envelope(meta["disposition"],meta["disposition_at"],meta["disposition_ref"],required=True),"fields":{}}
    if set(entries)!=set(FIELDS):raise ValueError("Campos incompletos o desconocidos")
    old=(previous or {}).get("fields",{})
    for k,(value,at,ref) in entries.items():
        if value=="":
            envelope(value,at,ref)
            if k in old and old[k] is None:raw["fields"][k]=None
            continue
        v=strict_json(value) if k in STRUCTURED else value
        # Keep untouched original numeric risk representations on form round-trip.
        if k=="reported_risk_percent" and old.get(k) is not None:
            original=old[k]["value"]
            if str(original)==value:v=original
        if v is None or v=="":raise ValueError("Use campo vacio para dato desconocido: "+k)
        raw["fields"][k]=envelope(v,at,ref)
    return raw

class Editor:
    def __init__(self,store):
        self.store=store;self.loaded_key=None;self.revision=None;self.loaded_input=None
    def open(self,origin,oid,as_of):
        k=key(origin,oid);row=self.store.latest(origin=origin,opportunity_id=oid)
        self.loaded_key=k;self.revision=row["revision"] if row else 0
        raw=row["input"] if row else blank(origin,oid,as_of)
        self.loaded_input=json.loads(pretty(raw));return raw
    def validate(self,raw):
        if self.loaded_key!=(raw["origin"]["value"],raw["opportunity_id"]):
            raise ValueError("Abra el origen e ID antes de guardar")
        if self.revision and (raw["day"],raw["session"])!=(self.loaded_input["day"],self.loaded_input["session"]):
            raise ValueError("Fecha y sesion son inmutables en registros guardados")
        return verified_payload(decode(raw))
    def save(self,raw,reason):
        data,_=self.validate(raw)
        row=self.store.save(record=decode(data),expected_revision=self.revision,revision_reason=reason or None)
        self.revision=row["revision"];self.loaded_input=json.loads(pretty(row["input"]));return row
    def history(self):
        if self.loaded_key is None:raise ValueError("Abra un registro primero")
        return self.store.history(origin=self.loaded_key[0],opportunity_id=self.loaded_key[1])

class OpportunityUI:
    put=staticmethod(JournalUI.put)
    get=staticmethod(JournalUI.get)
    text_panel=JournalUI.text_panel
    def __init__(self,root,store):
        self.root=root;self.store=store;self.editor=Editor(store);self.baseline=None
        root.title("Fede | Journal de oportunidades");root.geometry("1200x800");root.minsize(900,600)
        root.protocol("WM_DELETE_WINDOW",self.close)
        base=ttk.Frame(root,padding=12);base.pack(fill="both",expand=True)
        ttk.Label(base,text="Journal de oportunidades",font=("Segoe UI",17,"bold")).pack(anchor="w")
        ttk.Label(base,text="Registro aportado, no fills ni P&L. Origen explicito; sin conexion a broker.").pack(anchor="w")
        self.vars={k:tk.StringVar(root) for k in ("origin","opportunity_id","day","session","as_of","origin_at","origin_ref",
           "disposition","disposition_at","disposition_ref","revision_reason","filter_origin")}
        top=ttk.Frame(base);top.pack(fill="x",pady=8)
        ttk.Label(top,text="Origen").pack(side="left")
        ttk.Combobox(top,textvariable=self.vars["origin"],values=ORIGINS,state="readonly",width=19).pack(side="left",padx=5)
        ttk.Label(top,text="ID").pack(side="left")
        ttk.Entry(top,textvariable=self.vars["opportunity_id"],width=27).pack(side="left",padx=5)
        ttk.Button(top,text="Abrir / nuevo",command=self.open_record).pack(side="left",padx=4)
        self.revision_label=ttk.Label(top,text="Sin registro abierto");self.revision_label.pack(side="left",padx=8)
        self.tabs=ttk.Notebook(base);self.tabs.pack(fill="both",expand=True)
        meta=ttk.Frame(self.tabs,padding=12);self.tabs.add(meta,text="Identidad y estado")
        meta.columnconfigure(1,weight=1)
        for i,(k,label) in enumerate((("day","Fecha civil de fuente (AAAA-MM-DD)"),("session","Sesion declarada"),("as_of","Corte ISO-8601 con zona"),
             ("origin_at","Origen: disponibilidad ISO con zona"),("origin_ref","Origen: referencia"),("disposition","Estado declarado"),
             ("disposition_at","Estado: disponibilidad ISO con zona"),("disposition_ref","Estado: referencia"))):
            ttk.Label(meta,text=label).grid(row=i,column=0,sticky="w",padx=(0,10),pady=4)
            w=ttk.Combobox(meta,textvariable=self.vars[k],values=DISPOSITIONS,state="readonly") if k=="disposition" else ttk.Entry(meta,textvariable=self.vars[k])
            w.grid(row=i,column=1,sticky="ew",pady=4)
        ttk.Label(meta,text="No se presupone zona horaria ni disponibilidad de la fuente.").grid(row=8,column=0,columnspan=2,sticky="w",pady=6)
        page=ttk.Frame(self.tabs);self.tabs.add(page,text="Campos y evidencia")
        ttk.Label(page,text="Vacio = desconocido. JSON para campos estructurados; [] conserva lista vacia. Cada valor necesita fecha y referencia.").pack(anchor="w",pady=4)
        area=ttk.Frame(page);area.pack(fill="both",expand=True)
        canvas=tk.Canvas(area,highlightthickness=0);bar=ttk.Scrollbar(area,orient="vertical",command=canvas.yview)
        canvas.configure(yscrollcommand=bar.set);bar.pack(side="right",fill="y");canvas.pack(side="left",fill="both",expand=True)
        grid=ttk.Frame(canvas,padding=8);window=canvas.create_window((0,0),window=grid,anchor="nw")
        grid.bind("<Configure>",lambda e:canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>",lambda e:canvas.itemconfigure(window,width=e.width))
        for col,weight in ((1,3),(2,2),(3,2)):grid.columnconfigure(col,weight=weight)
        for i,h in enumerate(("Propiedad","Valor","Disponible ISO con zona","Referencia de evidencia")):
            ttk.Label(grid,text=h).grid(row=0,column=i,sticky="w",padx=3)
        self.fields={}
        for i,k in enumerate(FIELDS,1):
            row=i*2-1
            ttk.Label(grid,text=LABELS[k]).grid(row=row,column=0,sticky="nw",padx=3,pady=4)
            w=tk.Text(grid,height=3 if k in ("analysis_notes","correction_notes","after_chart_refs","ideal_trade_notes") else 2,wrap="word",font=("Segoe UI",10))
            w.grid(row=row,column=1,sticky="ew",padx=3,pady=3)
            at=tk.StringVar(root);ref=tk.StringVar(root)
            ttk.Entry(grid,textvariable=at,width=23).grid(row=row,column=2,sticky="ew",padx=3)
            ttk.Entry(grid,textvariable=ref,width=20).grid(row=row,column=3,sticky="ew",padx=3)
            if k in HINTS:ttk.Label(grid,text=HINTS[k],wraplength=360).grid(row=row+1,column=1,sticky="w",padx=3)
            self.fields[k]=(w,at,ref)
        output=ttk.Frame(self.tabs,padding=10);self.tabs.add(output,text="Validacion e historial")
        self.output=self.text_panel(output,readonly=True)
        records=ttk.Frame(self.tabs,padding=10);self.tabs.add(records,text="Registros por origen")
        filters=ttk.Frame(records);filters.pack(fill="x")
        ttk.Label(filters,text="Origen a consultar").pack(side="left")
        ttk.Combobox(filters,textvariable=self.vars["filter_origin"],values=ORIGINS,state="readonly",width=20).pack(side="left",padx=5)
        ttk.Button(filters,text="Actualizar",command=self.refresh).pack(side="left",padx=4)
        ttk.Button(filters,text="Abrir seleccionado",command=self.open_selected).pack(side="left")
        cols=("origin","id","day","session","revision","disposition")
        self.tree=ttk.Treeview(records,columns=cols,show="headings")
        for k,label in zip(cols,("Origen","ID","Fecha","Sesion","Revision","Estado")):
            self.tree.heading(k,text=label);self.tree.column(k,width=130)
        self.tree.pack(fill="both",expand=True);self.tree.bind("<Double-1>",lambda e:self.open_selected())
        self.vars["filter_origin"].trace_add("write",lambda *_:self.tree.delete(*self.tree.get_children()))
        bottom=ttk.Frame(base);bottom.pack(fill="x",pady=8)
        ttk.Label(bottom,text="Motivo de revision").pack(side="left")
        ttk.Entry(bottom,textvariable=self.vars["revision_reason"]).pack(side="left",fill="x",expand=True,padx=5)
        for label,cmd in (("Validar",self.preview),("Guardar revision",self.save),("Historial",self.show_history)):
            ttk.Button(bottom,text=label,command=cmd).pack(side="left",padx=3)
        self.status=ttk.Label(base,text="Seleccione origen e ID.");self.status.pack(anchor="w")
    def snapshot(self):
        return ({k:v.get() for k,v in self.vars.items() if k not in ("origin","opportunity_id","filter_origin","revision_reason")},
           {k:(self.get(w),at.get(),ref.get()) for k,(w,at,ref) in self.fields.items()})
    def dirty(self):return self.baseline is not None and self.snapshot()!=self.baseline
    def confirm_discard(self):
        return not self.dirty() or messagebox.askyesno("Cambios pendientes","Descartar cambios no guardados?",parent=self.root)
    def record(self):
        return form_raw({k:v.get() for k,v in self.vars.items()},
            {k:(self.get(w),at.get(),ref.get()) for k,(w,at,ref) in self.fields.items()},self.editor.loaded_input)
    def populate(self,raw):
        for k in ("day","session","as_of","opportunity_id"):self.vars[k].set(raw[k])
        for k in ("origin","disposition"):
            self.vars[k].set(raw[k]["value"])
            self.vars[k+"_at"].set(raw[k]["available_at"])
            self.vars[k+"_ref"].set(raw[k]["evidence_ref"])
        self.vars["revision_reason"].set("")
        for k,(w,at,ref) in self.fields.items():
            x=raw["fields"].get(k)
            self.put(w,"" if x is None else pretty(x["value"]) if k in STRUCTURED else str(x["value"]))
            at.set("" if x is None else x["available_at"]);ref.set("" if x is None else x["evidence_ref"])
        self.baseline=self.snapshot()
        self.revision_label.configure(text=f"Revision {self.editor.revision} | {raw['origin']['value']} | {raw['opportunity_id']}")
    def attempt(self,fn):
        try:fn()
        except (ValueError,TypeError,KeyError,AttributeError,OverflowError,OSError,sqlite3.Error) as e:
            messagebox.showerror("No se completo la accion",str(e),parent=self.root)
            self.status.configure(text="Revise los datos. No se completo la accion.")
    def _open(self):
        self.populate(self.editor.open(self.vars["origin"].get(),self.vars["opportunity_id"].get(),datetime.now(timezone.utc)))
        self.put(self.output,"");self.tabs.select(0);self.status.configure(text="Edicion local; guardado explicito.")
    def open_record(self):
        if self.confirm_discard():self.attempt(self._open)
    def preview(self):
        def run():
            _,r=self.editor.validate(self.record());self.put(self.output,pretty(r));self.tabs.select(2)
            self.status.configure(text="Validacion correcta. No guardado.")
        self.attempt(run)
    def save(self):
        def run():
            raw=self.record();self.editor.validate(raw)
            if not messagebox.askyesno("Guardar revision","Guardar esta oportunidad aportada, no una ejecucion?",parent=self.root):return
            row=self.editor.save(raw,self.vars["revision_reason"].get());self.populate(row["input"])
            self.put(self.output,pretty(row["review"]));self.tabs.select(2)
            self.status.configure(text=f"Revision guardada: {row['revision']}")
        self.attempt(run)
    def show_history(self):
        self.attempt(lambda:(self.put(self.output,pretty(self.editor.history())),self.tabs.select(2)))
    def refresh(self):
        def run():
            origin=self.vars["filter_origin"].get();rows=self.store.list_records(origin=origin)
            self.tree.delete(*self.tree.get_children())
            for row in rows:
                r=row["review"];self.tree.insert("","end",values=(r["origin"],r["opportunity_id"],r["source_date"],r["session"],row["revision"],r["disposition"]))
        self.attempt(run)
    def open_selected(self):
        sel=self.tree.selection()
        if not sel or not self.confirm_discard():return
        v=self.tree.item(sel[0],"values")
        self.vars["origin"].set(v[0]);self.vars["opportunity_id"].set(v[1]);self.attempt(self._open)
    def close(self):
        if self.confirm_discard():self.root.destroy()

def build():
    names=("fede_local_opportunity_store.py","fede_day33_opportunity_review.py","fede_local_journal_ui.py",
      "reports/fede_local_opportunity_store_2026-12-09.json")
    return {"ui":"offline Tkinter","input_hashes":{n:sha256((ROOT/n).read_bytes()).hexdigest() for n in names},
      "fields":list(FIELDS),"origins":list(ORIGINS),"field_evidence_editor":True,
      "preview_without_save":True,"explicit_origin_filter":True,"revision_history":True,
      "structured_fields_json":sorted(STRUCTURED),"actual_user_db_created":False,
      "limits":["no automatic source import, fill or PNL","no guided chart upload or visual chart viewer",
        "no encryption, backup or account namespace","no human visual layout certification"],
      "execution_authorized":False,"signals":0,"backtest_trades":0}

def main():
    parser=argparse.ArgumentParser(description="Journal local de oportunidades")
    parser.add_argument("--db",type=Path,default=DEFAULT_DB);parser.add_argument("--manifest",action="store_true")
    args=parser.parse_args()
    if args.manifest:
        PUBLIC.write_text(pretty(build())+chr(10),encoding="utf-8");return
    with OpportunityStore(args.db) as db:
        root=tk.Tk();OpportunityUI(root,db);root.mainloop()

if __name__=="__main__":main()

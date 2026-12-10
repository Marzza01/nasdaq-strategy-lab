"""Offline Tk journal editor. No broker, network, or trading operations."""
import argparse
from datetime import date,datetime,timezone
from pathlib import Path
import json
import sqlite3
from hashlib import sha256
import tkinter as tk
from tkinter import ttk,messagebox
from fede_local_journal_store import JournalStore,DEFAULT_DB,decode,verified_payload
from fede_historical_journal_review import DAY_FIELDS,LIST_FIELDS
from fede_2026_source_schedule import NY
from fede_2026_asia_pm_candidates import ROOT

PUBLIC=ROOT/"reports/fede_local_journal_ui_2026-12-09.json"
STATUSES={"Sin resolver":"unresolved","Sin operacion declarada":"no_trade_reported","Operaciones declaradas":"trades_reported"}
LABELS={"daily_bias":"Bias (bullish/bearish/neutral/unclear)","htf_context":"Contexto HTF",
 "confluences":"Confluencias","analysis_notes":"Notas de analisis","emotional_state":"Estado emocional",
 "mistake_tags":"Etiquetas de errores","correction_notes":"Correcciones","ideal_trade_review":"Trade ideal (hipotetico)",
 "before_chart_refs":"Referencias graficas antes","after_chart_refs":"Referencias graficas despues"}

def pretty(x):return json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False)
def strict_json(text):
    def pairs(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError("Clave JSON duplicada: "+k)
            d[k]=v
        return d
    def invalid(x):raise ValueError("Numero JSON no finito")
    return json.loads(text,object_pairs_hook=pairs,parse_constant=invalid)

def blank(day,session,as_of):
    return dict(day=day.isoformat(),session=session,as_of=as_of.isoformat(),
       status="unresolved",reason=None,evidence_ref="",context=dict.fromkeys(DAY_FIELDS),trades=[])

def read_form(values,context,trades_text):
    raw=dict(day=values["day"].strip(),session=values["session"],as_of=values["as_of"].strip(),
       status=values["status"],reason=values["reason"] or None,evidence_ref=values["evidence_ref"],
       context={k:(strict_json(context[k]) if context[k].strip() else None) if k in LIST_FIELDS
                else context[k] or None for k in DAY_FIELDS},trades=strict_json(trades_text))
    if not isinstance(raw["trades"],list):raise ValueError("Se requiere una lista JSON de operaciones")
    for trade in raw["trades"]:
        if not isinstance(trade,dict) or not isinstance(trade.get("order"),dict) or not isinstance(trade.get("entry_fill"),dict) or not isinstance(trade.get("exit_fills"),list) or any(not isinstance(x,dict) for x in trade["exit_fills"]):
            raise ValueError("Cada operacion requiere order, entry_fill y lista exit_fills")
    return decode(raw)

class Editor:
    def __init__(self,store):
        self.store=store;self.loaded_key=None;self.revision=None;self.loaded_input=None
    def open(self,day,session,as_of):
        row=self.store.latest(day=day,session=session)
        self.loaded_key=(day.isoformat(),session);self.revision=row["revision"] if row else 0
        raw=row["input"] if row else blank(day,session,as_of)
        self.loaded_input=json.loads(pretty(raw))
        return raw
    def validate(self,record):
        raw,review=verified_payload(record)
        if self.loaded_key!=(raw["day"],raw["session"]):raise ValueError("Abra la fecha y sesion antes de guardar")
        # A blank widget for an originally absent context field is not a correction.
        if self.loaded_input is not None:
            old=self.loaded_input["context"]
            raw["context"]={k:v for k,v in raw["context"].items() if k in old or v is not None}
        return verified_payload(decode(raw))
    def save(self,record,reason):
        raw,_=self.validate(record)
        row=self.store.save(record=decode(raw),expected_revision=self.revision,revision_reason=reason or None)
        self.revision=row["revision"];self.loaded_input=json.loads(pretty(row["input"]))
        return row
    def history(self):
        if self.loaded_key is None:raise ValueError("Abra un registro primero")
        return self.store.history(day=date.fromisoformat(self.loaded_key[0]),session=self.loaded_key[1])

class JournalUI:
    def __init__(self,root,store):
        self.root=root;self.editor=Editor(store);self.store=store;self.baseline=None
        root.title("Fede | Diario local de investigacion")
        root.geometry("1100x780");root.minsize(760,560)
        root.protocol("WM_DELETE_WINDOW",self.close)
        style=ttk.Style(root)
        if "clam" in style.theme_names():style.theme_use("clam")
        style.configure("Title.TLabel",font=("Segoe UI",17,"bold"))
        base=ttk.Frame(root,padding=14);base.pack(fill="both",expand=True)
        ttk.Label(base,text="Diario de trading",style="Title.TLabel").pack(anchor="w")
        ttk.Label(base,text="Registros aportados, no autenticados. Solo MNQ. Sin conexion al broker.").pack(anchor="w",pady=(0,10))
        top=ttk.Frame(base);top.pack(fill="x")
        self.vars={k:tk.StringVar(root) for k in ("day","session","as_of","status","reason","evidence_ref","revision_reason")}
        self.vars["day"].set(datetime.now(NY).date().isoformat());self.vars["session"].set("NY_AM")
        for i,(k,label) in enumerate((("day","Fecha NY (AAAA-MM-DD)"),("session","Sesion"))):
            ttk.Label(top,text=label).grid(row=0,column=2*i,sticky="w",padx=(0,5))
            ttk.Entry(top,textvariable=self.vars[k],width=18).grid(row=0,column=2*i+1,padx=(0,12))
        ttk.Button(top,text="Abrir / nuevo",command=self.open_record).grid(row=0,column=4,padx=5)
        self.revision_label=ttk.Label(top,text="Sin registro abierto");self.revision_label.grid(row=0,column=5,padx=5)
        self.tabs=ttk.Notebook(base);self.tabs.pack(fill="both",expand=True,pady=10)
        daypage=ttk.Frame(self.tabs);self.tabs.add(daypage,text="Dia y contexto")
        canvas=tk.Canvas(daypage,highlightthickness=0)
        scrollbar=ttk.Scrollbar(daypage,orient="vertical",command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right",fill="y");canvas.pack(side="left",fill="both",expand=True)
        daytab=ttk.Frame(canvas,padding=10);window=canvas.create_window((0,0),window=daytab,anchor="nw")
        daytab.bind("<Configure>",lambda e:canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>",lambda e:canvas.itemconfigure(window,width=e.width))
        daytab.columnconfigure(1,weight=1)
        for i,(k,label) in enumerate((("as_of","Corte ISO-8601 con zona"),("status","Estado declarado"),
             ("reason","Motivo de no operar / revision"),("evidence_ref","Referencia y origen de evidencia"))):
            ttk.Label(daytab,text=label).grid(row=i,column=0,sticky="w",padx=(0,10),pady=3)
            w=ttk.Combobox(daytab,textvariable=self.vars[k],values=list(STATUSES),state="readonly") if k=="status" else ttk.Entry(daytab,textvariable=self.vars[k])
            w.grid(row=i,column=1,sticky="ew",pady=3)
        ttk.Label(daytab,text="Origen: indique si es ejemplo de fuente, simulacion o registro propio. Listas: JSON; vacio = desconocido, [] = ninguno.").grid(row=4,column=0,columnspan=2,sticky="w",pady=5)
        self.context={}
        for i,k in enumerate(DAY_FIELDS,5):
            ttk.Label(daytab,text=LABELS[k]).grid(row=i,column=0,sticky="nw",padx=(0,10),pady=2)
            w=tk.Text(daytab,height=2 if k not in LIST_FIELDS else 1,wrap="word",font=("Segoe UI",10))
            w.grid(row=i,column=1,sticky="ew",pady=2);self.context[k]=w
        trade_tab=ttk.Frame(self.tabs,padding=10);self.tabs.add(trade_tab,text="Operaciones")
        ttk.Label(trade_tab,text="Edicion tecnica JSON v1. Pegue operaciones aportadas; no se generan fills.").pack(anchor="w")
        ttk.Button(trade_tab,text="Ver estructura requerida",command=self.show_template).pack(anchor="w",pady=5)
        self.trades=self.text_panel(trade_tab)
        output=ttk.Frame(self.tabs,padding=10);self.tabs.add(output,text="Validacion e historial")
        self.output=self.text_panel(output,readonly=True)
        records=ttk.Frame(self.tabs,padding=10);self.tabs.add(records,text="Registros guardados")
        self.tree=ttk.Treeview(records,columns=("day","session","revision","status","count"),show="headings")
        for k,label in zip(("day","session","revision","status","count"),("Fecha NY","Sesion","Revision","Estado","Operaciones")):
            self.tree.heading(k,text=label);self.tree.column(k,width=125)
        self.tree.pack(fill="both",expand=True)
        self.tree.bind("<Double-1>",lambda e:self.open_selected())
        ttk.Button(records,text="Actualizar listado",command=self.refresh).pack(side="left",pady=5)
        ttk.Button(records,text="Abrir seleccionado",command=self.open_selected).pack(side="left",padx=5)
        bottom=ttk.Frame(base);bottom.pack(fill="x")
        ttk.Label(bottom,text="Motivo de correccion").pack(side="left")
        ttk.Entry(bottom,textvariable=self.vars["revision_reason"]).pack(side="left",fill="x",expand=True,padx=8)
        for label,cmd in (("Validar",self.preview),("Guardar revision",self.save),("Historial",self.show_history)):
            ttk.Button(bottom,text=label,command=cmd).pack(side="left",padx=3)
        self.status=ttk.Label(base,text="Abra una fecha y sesion.");self.status.pack(anchor="w",pady=(8,0))
        self.put(self.trades,"[]")
    def text_panel(self,parent,readonly=False):
        frame=ttk.Frame(parent);frame.pack(fill="both",expand=True)
        w=tk.Text(frame,wrap="none",font=("Consolas",10))
        bar=ttk.Scrollbar(frame,orient="vertical",command=w.yview)
        horizontal=ttk.Scrollbar(frame,orient="horizontal",command=w.xview)
        w.configure(yscrollcommand=bar.set,xscrollcommand=horizontal.set)
        frame.rowconfigure(0,weight=1);frame.columnconfigure(0,weight=1)
        w.grid(row=0,column=0,sticky="nsew");bar.grid(row=0,column=1,sticky="ns");horizontal.grid(row=1,column=0,sticky="ew")
        if readonly:w.configure(state="disabled")
        return w
    @staticmethod
    def put(w,text):
        old=str(w.cget("state"));w.configure(state="normal");w.delete("1.0","end");w.insert("1.0",text);w.configure(state=old)
    @staticmethod
    def get(w):return w.get("1.0","end-1c")
    def snapshot(self):
        return ({k:v.get() for k,v in self.vars.items() if k not in ("day","session","revision_reason")},
                {k:self.get(w) for k,w in self.context.items()},self.get(self.trades))
    def dirty(self):return self.baseline is not None and self.snapshot()!=self.baseline
    def confirm_discard(self):
        return not self.dirty() or messagebox.askyesno("Cambios pendientes","Descartar cambios no guardados?",parent=self.root)
    def record(self):
        v={k:x.get() for k,x in self.vars.items()}
        v["status"]=STATUSES.get(v["status"],v["status"])
        return read_form(v,{k:self.get(w) for k,w in self.context.items()},self.get(self.trades))
    def populate(self,r):
        for k in ("day","session","as_of","reason","evidence_ref"):self.vars[k].set(r[k] or "")
        self.vars["status"].set(next(k for k,v in STATUSES.items() if v==r["status"]))
        self.vars["revision_reason"].set("")
        for k,w in self.context.items():
            v=r["context"].get(k);self.put(w,"" if v is None else pretty(v) if k in LIST_FIELDS else v)
        self.put(self.trades,pretty(r["trades"]))
        self.baseline=self.snapshot()
        self.revision_label.configure(text="Revision "+str(self.editor.revision))
    def attempt(self,fn):
        try:fn()
        except (ValueError,TypeError,KeyError,IndexError,OverflowError,OSError,sqlite3.Error) as e:
            messagebox.showerror("No se completo la accion",str(e),parent=self.root)
            self.status.configure(text="No se completo la accion. Revise los datos.")
    def open_record(self):
        if not self.confirm_discard():return
        self.attempt(self._open)
    def _open(self):
        day=date.fromisoformat(self.vars["day"].get().strip());session=self.vars["session"].get()
        r=self.editor.open(day,session,datetime.now(timezone.utc));self.populate(r)
        self.status.configure(text="Registro abierto. Los cambios requieren guardado explicito.")
    def preview(self):
        def run():
            _,r=self.editor.validate(self.record());self.put(self.output,pretty(r));self.tabs.select(2)
            self.status.configure(text="Validacion correcta. No se ha guardado.")
        self.attempt(run)
    def save(self):
        def run():
            record=self.record();self.editor.validate(record)
            if not messagebox.askyesno("Guardar revision","Guardar este registro aportado en la base local?",parent=self.root):return
            row=self.editor.save(record,self.vars["revision_reason"].get());self.populate(row["input"])
            self.put(self.output,pretty(row["review"]));self.tabs.select(2)
            self.status.configure(text="Revision guardada: "+str(row["revision"]))
        self.attempt(run)
    def show_history(self):
        self.attempt(lambda:(self.put(self.output,pretty(self.editor.history())),self.tabs.select(2)))
    def refresh(self):
        def run():
            rows=self.store.list_records()
            self.tree.delete(*self.tree.get_children())
            for r in rows:
                x=r["review"];self.tree.insert("","end",values=(x["journal_date_ny"],x["session"],r["revision"],x["reported_status"],len(x["supplied_trade_reviews"])))
        self.attempt(run)
    def open_selected(self):
        sel=self.tree.selection()
        if not sel or not self.confirm_discard():return
        v=self.tree.item(sel[0],"values");self.vars["day"].set(v[0]);self.vars["session"].set(v[1]);self.attempt(self._open)
    def show_template(self):
        template={"trade_id":"<ID unico>","side":"1 long / -1 short (entero)","order":{"type":"market o limit",
          "requested_at":"ISO con zona","limit_price":None,"contracts":"entero positivo","evidence_ref":"referencia"},
          "entry_fill":{"at":"ISO con zona","known_at":"ISO con zona","evidence_ref":"referencia","price":"precio MNQ",
             "contracts":"entero positivo","commission_usd":"importe exacto"},
          "exit_fills":[],"planned_risk_usd":None,"setup_rating":None,"analysis_notes":None,
          "stop_reference":None,"target_reference":None,"management_notes":None}
        self.put(self.output,"Esquema orientativo, NO es una operacion valida. Cada salida usa la estructura de entry_fill."+chr(10)*2+pretty(template));self.tabs.select(2)
    def close(self):
        if self.confirm_discard():self.root.destroy()

def build():
    inputs=("fede_local_journal_store.py","fede_historical_journal_review.py","reports/fede_local_journal_store_2026-12-09.json")
    return {"ui":"offline Tkinter desktop v1","input_hashes":{n:sha256((ROOT/n).read_bytes()).hexdigest() for n in inputs},
      "capabilities":["daily form","explicit unknown vs no-trade","technical JSON supplied trades","preview without saving",
       "explicit confirmation","expected revision conflict","history and saved record listing"],
      "limits":["no native guided trade/fill editor","no vendor connection","no encryption or backup","no automatic scoring",
       "no original Day33 template fidelity claim","no actual user journal records created"],
      "signals":0,"backtest_trades":0,"execution_authorized":False}

def main():
    parser=argparse.ArgumentParser(description="Diario local de Fede")
    parser.add_argument("--db",type=Path,default=DEFAULT_DB)
    parser.add_argument("--manifest",action="store_true")
    args=parser.parse_args()
    if args.manifest:
        PUBLIC.write_text(pretty(build())+chr(10),encoding="utf-8");return
    with JournalStore(args.db) as db:
        root=tk.Tk();JournalUI(root,db);root.mainloop()

if __name__=="__main__":main()

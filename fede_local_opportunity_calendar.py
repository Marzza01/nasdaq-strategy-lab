"""Local historical opportunity calendar: supplied records, not trading statistics."""
import argparse,calendar,json
from datetime import date
from hashlib import sha256
from pathlib import Path
import tkinter as tk
from tkinter import ttk
from fede_day33_opportunity_review import ORIGINS,DISPOSITIONS
from fede_local_opportunity_store import OpportunityStore,DEFAULT_DB
from fede_local_chart_journal_ui import ChartOpportunityUI
from fede_local_chart_assets import ChartAssets,DEFAULT_ROOT
from fede_2026_asia_pm_candidates import ROOT

PUBLIC=ROOT/"reports/fede_local_opportunity_calendar_2026-12-09.json"
LABELS={"not_taken_reported":"No tomada","taken_reported":"Tomada declarada",
    "unresolved":"Sin resolver","ideal_counterfactual":"Ideal hipotetica"}

def month_check(year,month):
    if type(year) is not int or type(month) is not int or not 1<=year<=9999 or not 1<=month<=12:
        raise ValueError("Mes o ano invalido")

def month_view(*,store,origin,year,month):
    month_check(year,month)
    if origin not in ORIGINS:raise ValueError("Seleccione un origen explicito")
    days={d:[] for d in range(1,calendar.monthrange(year,month)[1]+1)}
    for row in store.list_records(origin=origin):
        r=row["review"]
        if r["origin"]!=origin:raise ValueError("Origen de registro incompatible")
        day=date.fromisoformat(r["source_date"])
        if (day.year,day.month)!=(year,month):continue
        if r["disposition"] not in DISPOSITIONS:raise ValueError("Estado desconocido")
        days[day.day].append({"opportunity_id":r["opportunity_id"],"source_date":r["source_date"],
          "session":r["session"],"revision":row["revision"],"disposition":r["disposition"],
          "reported_outcome":r["fields"]["reported_outcome"],"grade":r["fields"]["grade"],
          "reported_clock":r["fields"]["reported_clock"]})
    result=[]
    for day,entries in days.items():
        entries.sort(key=lambda r:(r["session"],r["opportunity_id"]))
        counts={state:sum(r["disposition"]==state for r in entries) for state in DISPOSITIONS}
        result.append({"day":day,"date":date(year,month,day).isoformat(),"entries":entries,
          "entry_count":len(entries),"reported_dispositions":counts,
          "record_status":"records_present" if entries else "no_records",
          "session_coverage_verified":False,"no_trade_day_confirmed":False,
          "actual_trade_count":None,"pnl":None})
    return {"origin":origin,"year":year,"month":month,"days":result,
      "calendar_weeks":calendar.Calendar(firstweekday=0).monthdayscalendar(year,month),
      "record_count":sum(d["entry_count"] for d in result),
      "actual_trade_count":None,"pnl":None,"execution_authorized":False}

class CalendarOpportunityUI(ChartOpportunityUI):
    def __init__(self,root,store,assets):
        super().__init__(root,store,assets)
        page=ttk.Frame(self.tabs,padding=10);self.tabs.add(page,text="Calendario")
        controls=ttk.Frame(page);controls.pack(fill="x")
        today=date.today()
        self.cal_vars={k:tk.StringVar(root,value=v) for k,v in
          (("origin",""),("year",str(today.year)),("month",str(today.month)))}
        ttk.Label(controls,text="Origen").pack(side="left")
        ttk.Combobox(controls,textvariable=self.cal_vars["origin"],values=ORIGINS,state="readonly",width=20).pack(side="left",padx=5)
        for k,label,width in (("year","Ano",6),("month","Mes",4)):
            ttk.Label(controls,text=label).pack(side="left")
            ttk.Entry(controls,textvariable=self.cal_vars[k],width=width).pack(side="left",padx=5)
        ttk.Button(controls,text="Anterior",command=lambda:self.attempt(lambda:self.shift(-1))).pack(side="left",padx=3)
        ttk.Button(controls,text="Siguiente",command=lambda:self.attempt(lambda:self.shift(1))).pack(side="left",padx=3)
        ttk.Button(controls,text="Consultar",command=lambda:self.attempt(self.refresh_calendar)).pack(side="left",padx=3)
        self.cal_note=ttk.Label(page,text="Sin registros no significa sin trade. Estados aportados; sin P&L.")
        self.cal_note.pack(anchor="w",pady=5)
        self.cal_grid=ttk.Frame(page);self.cal_grid.pack(fill="x")
        self.cal_tree=ttk.Treeview(page,columns=("id","session","status","result","grade","clock","rev"),show="headings",height=6)
        for k,label in zip(("id","session","status","result","grade","clock","rev"),("ID","Sesion","Estado declarado","Resultado","Grado","Hora","Rev.")):
            self.cal_tree.heading(k,text=label);self.cal_tree.column(k,width=110 if k!="status" else 170)
        self.cal_tree.pack(fill="both",expand=True,pady=6)
        self.cal_tree.bind("<Double-1>",lambda e:self.attempt(self.open_calendar_selected))
        ttk.Button(page,text="Abrir oportunidad seleccionada",command=lambda:self.attempt(self.open_calendar_selected)).pack(anchor="w")
        self.cal_data=None;self.cal_selected=None
        for v in self.cal_vars.values():v.trace_add("write",lambda *_:self.invalidate_calendar())
    def invalidate_calendar(self):
        self.cal_data=None;self.cal_selected=None
        for w in self.cal_grid.winfo_children():w.destroy()
        self.cal_tree.delete(*self.cal_tree.get_children())
        self.cal_note.configure(text="Consulte el origen y mes. Ausencia de registros no prueba ausencia de operaciones.")
    def selection_key(self):
        return (self.cal_vars["origin"].get(),int(self.cal_vars["year"].get()),int(self.cal_vars["month"].get()))
    def shift(self,delta):
        _,y,m=self.selection_key();month_check(y,m)
        y,m=divmod(y*12+m-1+delta,12);m+=1;month_check(y,m)
        self.cal_vars["year"].set(str(y));self.cal_vars["month"].set(str(m))
        if self.cal_vars["origin"].get() in ORIGINS:self.refresh_calendar()
    def refresh_calendar(self):
        self.invalidate_calendar()
        origin,y,m=self.selection_key()
        data=month_view(store=self.store,origin=origin,year=y,month=m)
        self.cal_data=data
        for i,label in enumerate(("Lun","Mar","Mie","Jue","Vie","Sab","Dom")):
            self.cal_grid.columnconfigure(i,weight=1,uniform="day")
            ttk.Label(self.cal_grid,text=label).grid(row=0,column=i,pady=2)
        for i,week in enumerate(data["calendar_weeks"],1):
            for col,day in enumerate(week):
                if day==0:continue
                d=data["days"][day-1]
                label=str(day)+chr(10)+(f"{d['entry_count']} registro(s)" if d["entry_count"] else "Sin registros")
                ttk.Button(self.cal_grid,text=label,command=lambda day=day:self.attempt(lambda:self.select_day(day))).grid(row=i,column=col,sticky="ew",padx=2,pady=2)
        self.cal_note.configure(text=f"{origin} | {y:04d}-{m:02d} | {data['record_count']} registros. Seleccione un dia.")
    def select_day(self,day):
        if self.cal_data is None:raise ValueError("Consulte primero")
        if not 1<=day<=len(self.cal_data["days"]):raise ValueError("Dia invalido")
        d=self.cal_data["days"][day-1];self.cal_selected=d
        self.cal_tree.delete(*self.cal_tree.get_children())
        for r in d["entries"]:
            self.cal_tree.insert("","end",values=(r["opportunity_id"],r["session"],LABELS[r["disposition"]],
                r["reported_outcome"] or "?",r["grade"] or "?",r["reported_clock"] or "?",r["revision"]))
        self.cal_note.configure(text=f"{d['date']} | {d['entry_count']} registros; no certifica operaciones ni cobertura del dia.")
    def open_calendar_selected(self):
        sel=self.cal_tree.selection()
        if not sel or self.cal_data is None or self.cal_selected is None:return
        if self.selection_key()!=(self.cal_data["origin"],self.cal_data["year"],self.cal_data["month"]):
            raise ValueError("Consulta desactualizada")
        idx=self.cal_tree.index(sel[0]);r=self.cal_selected["entries"][idx]
        if not self.confirm_discard():return
        self.vars["origin"].set(self.cal_data["origin"]);self.vars["opportunity_id"].set(r["opportunity_id"]);self._open()
    def save(self):
        before=self.editor.revision
        super().save()
        if self.editor.revision!=before:self.invalidate_calendar()

def build():
    names=("fede_local_opportunity_store.py","fede_local_chart_journal_ui.py",
      "reports/fede_journal_source_parity_review_2026-12-09.json")
    return {"input_hashes":{n:sha256((ROOT/n).read_bytes()).hexdigest() for n in names},
      "source_id":"4lS0aS8TIG0","source_frame":780,
      "calendar_origin_required":True,"multiple_records_per_date":True,"latest_revision_only":True,
      "absent_day_not_no_trade":True,"reported_status_not_actual_trade":True,
      "chart_editor_retained":True,"actual_user_data_accessed":False,
      "limits":["civil source date, not authenticated market session calendar",
       "counts of saved opportunities, not trades, performance or source rule",
       "manual refresh; loads all latest records in selected origin",
       "no Notion sync, no full layout inspection"],
      "execution_authorized":False,"signals":0,"backtest_trades":0}

def main():
    parser=argparse.ArgumentParser(description="Journal local: calendario de oportunidades")
    parser.add_argument("--db",type=Path,default=DEFAULT_DB)
    parser.add_argument("--assets",type=Path,default=DEFAULT_ROOT)
    parser.add_argument("--manifest",action="store_true")
    args=parser.parse_args()
    if args.manifest:
        PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8");return
    with OpportunityStore(args.db) as db:
        root=tk.Tk();CalendarOpportunityUI(root,db,ChartAssets(args.assets));root.mainloop()

if __name__=="__main__":main()

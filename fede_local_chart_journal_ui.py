"""Optional local chart-enabled launchers for the two existing journal editors."""
import argparse,base64,json
from pathlib import Path
from hashlib import sha256
import tkinter as tk
from tkinter import ttk,filedialog,messagebox,simpledialog
from fede_local_chart_assets import ChartAssets,DEFAULT_ROOT,bounded_read,REF
from fede_local_journal_ui import JournalUI,strict_json,pretty
from fede_local_opportunity_ui import OpportunityUI
from fede_local_journal_store import JournalStore,DEFAULT_DB as JOURNAL_DB
from fede_local_opportunity_store import OpportunityStore,DEFAULT_DB as OPP_DB
from fede_day33_opportunity_review import GROUPS
from fede_2026_asia_pm_candidates import ROOT

PUBLIC=ROOT/"reports/fede_local_chart_journal_ui_2026-12-09.json"

def parsed(text,group=None):
    raw=strict_json(text) if text.strip() else None
    if group is None:
        groups=[raw]
    else:
        if group not in GROUPS:raise ValueError("Unknown chart timeframe")
        if raw is not None and (not isinstance(raw,dict) or set(raw)-set(GROUPS)):
            raise ValueError("Expected chart group mapping")
        groups=[] if raw is None else raw.values()
    for v in groups:
        if v is not None and (not isinstance(v,list) or any(not isinstance(x,str) or not x.strip() for x in v)):
            raise ValueError("Expected chart reference list")
    return raw

def refs(text,group=None):
    raw=parsed(text,group)
    return (raw if group is None else (raw or {}).get(group)) or []

def append_ref(text,reference,group=None):
    raw=parsed(text,group)
    if reference in refs(text,group):return text
    if group is None:
        raw=raw or [];raw.append(reference)
    else:
        raw=raw or {}
        if raw.get(group) is None:raw[group]=[]
        raw[group].append(reference)
    return pretty(raw)

def local_refs(text,scope,group=None):
    return [r for r in refs(text,group) if REF.fullmatch(r) and REF.fullmatch(r)[1]==scope]

def photo(root,data):
    return tk.PhotoImage(master=root,data=base64.b64encode(data).decode("ascii"),format="png")

class ChartMenu:
    def install_charts(self,assets):
        self.assets=assets
        menu=tk.Menu(self.root);charts=tk.Menu(menu,tearoff=False)
        for label,field,group in self.chart_fields():
            sub=tk.Menu(charts,tearoff=False)
            sub.add_command(label="Adjuntar PNG",command=lambda f=field,g=group:self.chart_action(lambda:self.attach(f,g)))
            sub.add_command(label="Ver PNG local",command=lambda f=field,g=group:self.chart_action(lambda:self.choose_preview(f,g)))
            charts.add_cascade(label=label,menu=sub)
        menu.add_cascade(label="Graficos locales",menu=charts);self.root.config(menu=menu)
    def chart_action(self,fn):
        def run():
            try:fn()
            except tk.TclError as e:raise ValueError("No se pudo decodificar o mostrar el PNG") from e
        self.attempt(run)
    def attach(self,field,group):
        scope=self.chart_scope();w=self.chart_widget(field);old=self.get(w)
        parsed(old,group)
        source=filedialog.askopenfilename(parent=self.root,title="Seleccione un grafico PNG",filetypes=[("PNG","*.png")])
        if not source:return
        data=bounded_read(source)
        image=photo(self.root,data);del image
        if not messagebox.askyesno("Copiar grafico","Guardar copia PNG privada local? El original no se modifica.",parent=self.root):return
        if scope!=self.chart_scope() or old!=self.get(w):raise ValueError("El borrador cambio; vuelva a seleccionar")
        reference=self.assets.add_bytes(scope=scope,data=data)
        new=append_ref(old,reference,group)
        if new!=old:
            self.put(w,new);self.chart_changed(field)
        self.status.configure(text="Copia local creada o reutilizada. Revise evidencia y guarde el borrador.")
    def choose_preview(self,field,group):
        scope=self.chart_scope()
        local=local_refs(self.get(self.chart_widget(field)),scope,group)
        if not local:raise ValueError("Sin referencias PNG locales de este origen")
        prompt=chr(10).join(f"{i+1}. {r[-16:]}" for i,r in enumerate(local))
        n=simpledialog.askinteger("Grafico","Seleccione una referencia:"+chr(10)+prompt,minvalue=1,maxvalue=len(local),parent=self.root)
        if n is not None:self.preview_reference(scope,local[n-1])
    def preview_reference(self,scope,reference):
        if scope!=self.chart_scope():raise ValueError("Origen distinto del registro abierto")
        data=self.assets.read(scope=scope,reference=reference)
        image=photo(self.root,data)
        win=tk.Toplevel(self.root);win.title("Grafico local | "+reference[-16:]);win.geometry("1000x700")
        frame=ttk.Frame(win);frame.pack(fill="both",expand=True)
        factor=max(1,(image.width()+899)//900,(image.height()+599)//600)
        state={"image":image,"shown":image}
        canvas=tk.Canvas(frame,highlightthickness=0);canvas.grid(row=0,column=0,sticky="nsew")
        xbar=ttk.Scrollbar(frame,orient="horizontal",command=canvas.xview);xbar.grid(row=1,column=0,sticky="ew")
        ybar=ttk.Scrollbar(frame,orient="vertical",command=canvas.yview);ybar.grid(row=0,column=1,sticky="ns")
        canvas.config(xscrollcommand=xbar.set,yscrollcommand=ybar.set);frame.rowconfigure(0,weight=1);frame.columnconfigure(0,weight=1)
        def show(f):
            state["shown"]=state["image"] if f==1 else state["image"].subsample(f,f)
            canvas.delete("all");canvas.create_image(0,0,anchor="nw",image=state["shown"])
            canvas.configure(scrollregion=canvas.bbox("all"))
        controls=ttk.Frame(win);controls.pack(fill="x")
        ttk.Button(controls,text="Ajustar",command=lambda:show(factor)).pack(side="left")
        ttk.Button(controls,text="Tamano original",command=lambda:show(1)).pack(side="left")
        show(factor);win._chart_images=state
        return win

class ChartJournalUI(ChartMenu,JournalUI):
    def __init__(self,root,store,assets):
        JournalUI.__init__(self,root,store);self.install_charts(assets)
    def chart_fields(self):
        return [("Antes de operar","before_chart_refs",None),("Despues de operar","after_chart_refs",None)]
    def chart_scope(self):
        if self.editor.loaded_key is None or self.editor.loaded_key!=(self.vars["day"].get().strip(),self.vars["session"].get()):
            raise ValueError("Abra la fecha y sesion correctas")
        return "supplied_journal"
    def chart_widget(self,field):return self.context[field]
    def chart_changed(self,field):self.vars["evidence_ref"].set("")

class ChartOpportunityUI(ChartMenu,OpportunityUI):
    def __init__(self,root,store,assets):
        OpportunityUI.__init__(self,root,store);self.install_charts(assets)
    def chart_fields(self):
        return [(f"Posterior {g}","after_chart_refs",g) for g in GROUPS]+[("Trade ideal","ideal_chart_refs",None)]
    def chart_scope(self):
        k=(self.vars["origin"].get(),self.vars["opportunity_id"].get())
        if self.editor.loaded_key is None or k!=self.editor.loaded_key:raise ValueError("Abra el origen e ID correctos")
        return k[0]
    def chart_widget(self,field):return self.fields[field][0]
    def chart_changed(self,field):
        _,at,ref=self.fields[field];at.set("");ref.set("")

def build():
    names=("fede_local_chart_assets.py","fede_local_journal_ui.py","fede_local_opportunity_ui.py")
    return {"input_hashes":{n:sha256((ROOT/n).read_bytes()).hexdigest() for n in names},
      "standalone_launchers":True,"scope_namespaces":True,"png_only":True,
      "opportunity_groups":list(GROUPS),"journal_before_after":True,"ideal_refs":True,
      "native_preview":True,"chart_assets_in_database_backups":False,
      "actual_user_assets_accessed":False,"limits":["PNG only; original bytes retain metadata",
       "manual evidence; logical scope is not authentication or encryption",
       "copies survive abandoned drafts; no deletion manager",
       "no external references opened, no asset backup or source chart import",
       "existing text fields may still contain unverified references"],
      "execution_authorized":False,"signals":0,"backtest_trades":0}

def main():
    parser=argparse.ArgumentParser(description="Journal local con graficos PNG")
    parser.add_argument("kind",choices=("journal","opportunities","manifest"))
    parser.add_argument("--db",type=Path);parser.add_argument("--assets",type=Path,default=DEFAULT_ROOT)
    args=parser.parse_args()
    if args.kind=="manifest":
        PUBLIC.write_text(pretty(build())+chr(10),encoding="utf-8");return
    cls,ui,default=(JournalStore,ChartJournalUI,JOURNAL_DB) if args.kind=="journal" else (OpportunityStore,ChartOpportunityUI,OPP_DB)
    with cls(args.db or default) as db:
        root=tk.Tk();ui(root,db,ChartAssets(args.assets));root.mainloop()

if __name__=="__main__":main()

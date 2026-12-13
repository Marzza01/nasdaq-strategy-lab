"""Private full October dossier panel; reuse storage and review implementations."""
from pathlib import Path
import tkinter as tk
from tkinter import ttk,filedialog
from fede_october_full_context459 import FullContextStore,FORMAT
from fede_october_dossier413 import backup,restore,verify_archive,read_json
from fede_local_journal_backup import write_new
from fede_october_diagnostic_views496 import MODES as DIAGNOSTIC_MODES, derive, section as diagnostic_section, export as diagnostic_export

OPTS=dict(store_type=FullContextStore,format_id=FORMAT)
MODULES=("Resumen","Gestion estructural","Economia","Vigencia","BOS / MSS / CISD","Segunda oportunidad","Detalle")+DIAGNOSTIC_MODES
def section(r,mode):
    a=r["consolidated"]
    if mode=="Resumen":
        return dict(ultimo_evento=r["consolidated"]["bound"]["accounting"]["timeline"][-1]["at"],
            gestion_estructural="revision disponible",
            economia=dict(exposicion_maxima_usd=a["economics"]["peak_conservative_exposure_usd_exact"],
                dentro_presupuesto=a["economics"]["historical_peak_within_daily_budget"]),
            vigencia=dict(diagnosticos=a["freshness"]["crossing_diagnostics"]),
            estructura_cisd=None if r["structure"] is None else r["structure"]["context_label"],
            segunda_oportunidad=None if r["second_opportunity"] is None else r["second_opportunity"]["diagnostics"],
            certificacion_fuente=False,ejecucion_autorizada=False,
            review_sha256=r["review_sha256"])
    return {"Gestion estructural":a["bound"],"Economia":a["economics"],"Vigencia":a["freshness"],
            "BOS / MSS / CISD":r["structure"],"Segunda oportunidad":r["second_opportunity"],"Detalle":r}[mode]
class FullOctoberPanel:
    def __init__(self,ui):
        self.ui=ui;self.path=None;self.selected_hash=None
        page=ttk.Frame(ui.tabs,padding=10);ui.tabs.add(page,text="Octubre integral")
        ttk.Label(page,text="Revision privada de octubre. Cinco modulos; sin seleccion automatica ni ejecucion.").pack(anchor="w")
        ttk.Label(page,text="Respaldos y exportaciones no cifrados: contienen datos privados. Use una ubicacion local segura.",wraplength=850).pack(anchor="w")
        self.status=tk.StringVar(ui.root,value="Abra o cree un expediente integral independiente.")
        ttk.Label(page,textvariable=self.status,wraplength=850).pack(anchor="w",pady=4)
        a=ttk.Frame(page);a.pack(fill="x",pady=4)
        for label,fn in (("Abrir",self.open),("Crear",self.create),("Guardar JSON",self.save),("Actualizar",self.refresh)):
            ttk.Button(a,text=label,command=lambda f=fn:ui.attempt(f)).pack(side="left",padx=2)
        self.choice=tk.StringVar(ui.root)
        self.box=ttk.Combobox(page,textvariable=self.choice,state="readonly");self.box.pack(fill="x")
        self.box.bind("<<ComboboxSelected>>",lambda e:ui.attempt(self.show))
        b=ttk.Frame(page);b.pack(fill="x",pady=4)
        self.mode=tk.StringVar(ui.root,value=MODULES[0])
        self.mode_box=ttk.Combobox(b,textvariable=self.mode,values=MODULES,state="readonly",width=24);self.mode_box.pack(side="left")
        self.mode_box.bind("<<ComboboxSelected>>",lambda e:ui.attempt(self.show))
        ttk.Button(b,text="Ver revision",command=lambda:ui.attempt(self.show)).pack(side="left",padx=4)
        self.output=ui.text_panel(page,readonly=True)
        a=ttk.Frame(page);a.pack(fill="x",pady=4)
        for label,fn in (("Exportar revision privada",self.export),("Exportar diagnosticos",self.export_diagnostics),("Respaldar",self.backup),("Verificar",self.verify),("Restaurar a archivo nuevo",self.restore)):
            ttk.Button(a,text=label,command=lambda f=fn:ui.attempt(f)).pack(side="left",padx=2)
    def display(self,x):
        import json
        self.ui.put(self.output,json.dumps(x,indent=2,ensure_ascii=False));return x
    def invalidate(self,message):
        self.selected_hash=None;self.status.set(message);self.ui.put(self.output,"")
    def require(self):
        if self.path is None:raise ValueError("Abra o cree una base integral de octubre")
        return self.path
    def load_path(self,path,create=False):
        self.path=None;self.choice.set("");self.box.configure(values=[]);self.invalidate("Base sin validar.")
        p=Path(path).resolve()
        if create:
            write_new(p,b"")
            try:
                with FullContextStore(p,create=True) as s:rows=s.history()
            except BaseException:p.unlink(missing_ok=True);raise
        else:
            with FullContextStore(p) as s:rows=s.history()
        self.path=p;return self.rows(rows)
    def rows(self,rows):
        hashes=[r["row_hash"] for r in rows]
        self.box.configure(values=hashes);self.choice.set(hashes[-1] if hashes else "")
        self.selected_hash=None;self.status.set(str(self.path)+" | "+str(len(rows))+" revisiones")
        if rows:self.show()
        else:self.display(dict(revisions=[],execution_authorized=False))
        return rows
    def refresh(self):
        self.invalidate("Revalidando base...")
        with FullContextStore(self.require()) as s:return self.rows(s.history())
    def open(self):
        p=filedialog.askopenfilename(parent=self.ui.root,filetypes=[("SQLite","*.db *.sqlite3")])
        if p:return self.load_path(p)
    def create(self):
        p=filedialog.asksaveasfilename(parent=self.ui.root,defaultextension=".sqlite3")
        if p:return self.load_path(p,create=True)
    def save_path(self,path):
        self.invalidate("Solicitud sin validar.")
        with FullContextStore(self.require()) as s:r=s.save(read_json(path));rows=s.history()
        self.rows(rows);self.choice.set(r["row_hash"]);self.show();return r
    def save(self):
        p=filedialog.askopenfilename(parent=self.ui.root,filetypes=[("JSON","*.json")])
        if p:return self.save_path(p)
    def show(self):
        self.invalidate("Revision sin validar.")
        with FullContextStore(self.require()) as s:r=next((r for r in s.history() if r["row_hash"]==self.choice.get()),None)
        if r is None:raise ValueError("Seleccione una revision integral")
        value=diagnostic_section(derive(r),self.mode.get()) if self.mode.get() in DIAGNOSTIC_MODES else section(r["result"],self.mode.get())
        self.status.set(r["dossier_id"]+" | Revision "+str(r["revision"])+" | Sin ejecucion")
        self.display(value if value is not None else dict(estado="Contexto no aportado",execution_authorized=False))
        self.selected_hash=r["row_hash"];return r
    def export_path(self,p):
        old=self.selected_hash
        if old is None or old!=self.choice.get():raise ValueError("Revise la seleccion antes de exportar")
        r=self.show()
        if old!=r["row_hash"]:raise ValueError("La seleccion cambio")
        with FullContextStore(self.require()) as s:return s.export(old,p)
    def export_diagnostics_path(self,p):
        old=self.selected_hash
        if old is None or old!=self.choice.get():raise ValueError("Revise la seleccion antes de exportar")
        r=self.show()
        if old!=r["row_hash"]:raise ValueError("La seleccion cambio")
        return diagnostic_export(r,p)
    def export_diagnostics(self):
        p=filedialog.asksaveasfilename(parent=self.ui.root,defaultextension=".json")
        if p:return self.export_diagnostics_path(p)
    def export(self):
        p=filedialog.asksaveasfilename(parent=self.ui.root,defaultextension=".json")
        if p:return self.export_path(p)
    def backup(self):
        p=filedialog.asksaveasfilename(parent=self.ui.root,defaultextension=".json")
        if p:
            r=backup(self.require(),p,**OPTS);self.invalidate("Respaldo privado creado.");self.display(dict(revisions=len(r["rows"]),archive_sha256=r["archive_sha256"],encrypted=False));return r
    def verify(self):
        p=filedialog.askopenfilename(parent=self.ui.root,filetypes=[("JSON","*.json")])
        if p:
            r=verify_archive(p,**OPTS);self.invalidate("Respaldo verificado.");self.display(dict(revisions=len(r["rows"]),archive_sha256=r["archive_sha256"],encrypted=False));return r
    def restore(self):
        p=filedialog.askopenfilename(parent=self.ui.root,filetypes=[("JSON","*.json")])
        if p:
            dest=filedialog.asksaveasfilename(parent=self.ui.root,defaultextension=".sqlite3")
            if dest:
                r=restore(p,dest,**OPTS);self.load_path(dest);return r

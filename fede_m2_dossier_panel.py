"""Native M2 review panel; no connection to order or execution controls."""
from pathlib import Path
import tkinter as tk
from tkinter import ttk,filedialog
from fede_m2_dossier417 import M2Store,read_json,backup,restore,verify_archive,checklist
from fede_local_journal_store import canonical
from fede_local_journal_backup import write_new

class M2Panel:
    def __init__(self,ui):
        self.ui=ui;self.path=None
        page=ttk.Frame(ui.tabs,padding=10);ui.tabs.add(page,text="Expedientes M2")
        ttk.Label(page,text="Agosto: revision de continuacion. Datos privados, sin ejecucion.").pack(anchor="w")
        a=ttk.Frame(page);a.pack(fill="x",pady=6)
        for label,fn in (("Abrir",self.open),("Crear",self.create),("Guardar JSON",self.save),("Actualizar",self.refresh),("Ver",self.show),("Lista fuente",self.source_list)):
            ttk.Button(a,text=label,command=lambda f=fn:ui.attempt(f)).pack(side="left",padx=2)
        self.choice=tk.StringVar(ui.root)
        self.box=ttk.Combobox(page,textvariable=self.choice,state="readonly");self.box.pack(fill="x")
        self.output=ui.text_panel(page,readonly=True)
        a=ttk.Frame(page);a.pack(fill="x",pady=6)
        for label,fn in (("Exportar revision",self.export),("Exportar lista",self.export_list),("Respaldar",self.backup),("Verificar",self.verify),("Restaurar",self.restore)):
            ttk.Button(a,text=label,command=lambda f=fn:ui.attempt(f)).pack(side="left",padx=2)
    def display(self,x):
        import json
        self.ui.put(self.output,json.dumps(x,ensure_ascii=False,indent=2));return x
    def require(self):
        if self.path is None:raise ValueError("Abra o cree una base M2")
        return self.path
    def load_path(self,path,create=False):
        p=Path(path).resolve()
        if create:
            write_new(p,b"")
            try:
                with M2Store(p,create=True) as s:rows=s.history()
            except BaseException:p.unlink(missing_ok=True);raise
        else:
            with M2Store(p) as s:rows=s.history()
        self.path=p;return self.rows(rows)
    def rows(self,rows):
        hashes=[r["row_hash"] for r in rows]
        self.box.configure(values=hashes);self.choice.set(hashes[-1] if hashes else "")
        self.display(dict(database=str(self.path),head=hashes[-1] if hashes else None,
            revisions=[{k:r[k] for k in ("dossier_id","revision","row_hash")} for r in rows]))
        return rows
    def refresh(self):
        with M2Store(self.require()) as s:return self.rows(s.history())
    def open(self):
        p=filedialog.askopenfilename(parent=self.ui.root,filetypes=[("SQLite","*.db *.sqlite3")])
        if p:return self.load_path(p)
    def create(self):
        p=filedialog.asksaveasfilename(parent=self.ui.root,defaultextension=".sqlite3")
        if p:return self.load_path(p,create=True)
    def save_path(self,path):
        with M2Store(self.require()) as s:r=s.save(read_json(path));rows=s.history()
        self.rows(rows);self.choice.set(r["row_hash"]);self.display(r["result"]);return r
    def save(self):
        p=filedialog.askopenfilename(parent=self.ui.root,filetypes=[("JSON","*.json")])
        if p:return self.save_path(p)
    def show(self):
        with M2Store(self.require()) as s:r=next((r for r in s.history() if r["row_hash"]==self.choice.get()),None)
        if r is None:raise ValueError("Seleccione revision M2")
        self.display(r["result"]);return r
    def source_list(self):
        with M2Store(self.require()) as s:return self.display(checklist(s,self.choice.get()))
    def export(self):
        p=filedialog.asksaveasfilename(parent=self.ui.root,defaultextension=".json")
        if p:
            with M2Store(self.require()) as s:return s.export(self.choice.get(),p)
    def export_list(self):
        p=filedialog.asksaveasfilename(parent=self.ui.root,defaultextension=".json")
        if p:
            r=self.source_list();write_new(p,canonical(r).encode("utf-8"));return r
    def backup(self):
        p=filedialog.asksaveasfilename(parent=self.ui.root,defaultextension=".json")
        if p:
            r=backup(self.require(),p);self.display(dict(revisions=len(r["rows"]),archive_sha256=r["archive_sha256"],encrypted=False));return r
    def verify(self):
        p=filedialog.askopenfilename(parent=self.ui.root,filetypes=[("JSON","*.json")])
        if p:
            r=verify_archive(p);self.display(dict(revisions=len(r["rows"]),archive_sha256=r["archive_sha256"],encrypted=False));return r
    def restore(self):
        p=filedialog.askopenfilename(parent=self.ui.root,filetypes=[("JSON","*.json")])
        if p:
            dest=filedialog.asksaveasfilename(parent=self.ui.root,defaultextension=".sqlite3")
            if dest:
                r=restore(p,dest);self.load_path(dest);return r

"""Native M2 review panel; no connection to order or execution controls."""
from pathlib import Path
import tkinter as tk
from tkinter import ttk,filedialog
from fede_m2_dossier417 import M2Store,read_json,backup,restore,verify_archive,checklist
from fede_local_journal_store import canonical
from fede_local_journal_backup import write_new

class M2Panel:
    store_type=M2Store
    backup_fn=staticmethod(backup)
    restore_fn=staticmethod(restore)
    verify_fn=staticmethod(verify_archive)
    checklist_fn=staticmethod(checklist)
    model='M2'
    description='Agosto: revision de continuacion. Datos privados, sin ejecucion.'
    def __init__(self,ui):
        self.ui=ui;self.path=None
        page=ttk.Frame(ui.tabs,padding=10);ui.tabs.add(page,text="Expedientes "+self.model)
        ttk.Label(page,text=self.description).pack(anchor="w")
        a=ttk.Frame(page);a.pack(fill="x",pady=6)
        for label,fn in (("Abrir",self.open),("Crear",self.create),("Guardar JSON",self.save),("Actualizar",self.refresh),("Ver",self.show),("Lista fuente",self.source_list)):
            ttk.Button(a,text=label,command=lambda f=fn:ui.attempt(f)).pack(side="left",padx=2)
        self.choice=tk.StringVar(ui.root)
        self.box=ttk.Combobox(page,textvariable=self.choice,state="readonly");self.box.pack(fill="x")
        self.output=ui.text_panel(page,readonly=True)
        a=ttk.Frame(page);a.pack(fill="x",pady=6)
        for label,fn in (("Exportar revision",self.export),("Exportar lista",self.export_list),("Respaldar",self.backup),("Verificar",self.verify),("Restaurar",self.restore)):
            ttk.Button(a,text=label,command=lambda f=fn:ui.attempt(f)).pack(side="left",padx=2)
        a=ttk.Frame(page);a.pack(fill="x",pady=4)
        for label,fn in (("Comparar TP",self.show_target_offset),("Exportar comparacion TP",self.export_target_offset)):
            ttk.Button(a,text=label,command=lambda f=fn:ui.attempt(f)).pack(side="left",padx=2)
        a=ttk.Frame(page);a.pack(fill="x",pady=4)
        for label,fn in (("Cronologia SL",self.show_stop_chronology),("Exportar cronologia SL",self.export_stop_chronology)):
            ttk.Button(a,text=label,command=lambda f=fn:ui.attempt(f)).pack(side="left",padx=2)
    def show_target_offset(self):
        from fede_m23_target_offset_review import from_store
        self.ui.put(self.output,"")
        db=self.require();row=self.choice.get()
        if not row:raise ValueError("Seleccione revision "+self.model)
        with self.store_type(db) as s:r=from_store(model=self.model,store=s,row_hash=row)
        return self.display(r)
    def export_target_offset(self):
        from fede_m23_target_offset_review import export
        db=self.require();row=self.choice.get()
        if not row:raise ValueError("Seleccione revision "+self.model)
        p=filedialog.asksaveasfilename(parent=self.ui.root,defaultextension=".json",filetypes=[("JSON","*.json")])
        if not p:return
        if self.path!=db or self.choice.get()!=row:raise ValueError("La seleccion cambio; revise de nuevo")
        with self.store_type(db) as s:return export(model=self.model,store=s,row_hash=row,destination=p)
    def show_stop_chronology(self):
        from fede_m23_stop_attachment import from_store
        self.ui.put(self.output,"")
        db=self.require();row=self.choice.get()
        if not row:raise ValueError("Seleccione revision "+self.model)
        with self.store_type(db) as s:r=from_store(model=self.model,store=s,row_hash=row)
        return self.display(r)
    def export_stop_chronology(self):
        from fede_m23_stop_attachment import export
        db=self.require();row=self.choice.get()
        if not row:raise ValueError("Seleccione revision "+self.model)
        p=filedialog.asksaveasfilename(parent=self.ui.root,defaultextension=".json",filetypes=[("JSON","*.json")])
        if not p:return
        if self.path!=db or self.choice.get()!=row:raise ValueError("La seleccion cambio; revise de nuevo")
        with self.store_type(db) as s:return export(model=self.model,store=s,row_hash=row,destination=p)
    def display(self,x):
        import json
        self.ui.put(self.output,json.dumps(x,ensure_ascii=False,indent=2));return x
    def require(self):
        if self.path is None:raise ValueError("Abra o cree una base "+self.model)
        return self.path
    def load_path(self,path,create=False):
        p=Path(path).resolve()
        if create:
            write_new(p,b"")
            try:
                with self.store_type(p,create=True) as s:rows=s.history()
            except BaseException:p.unlink(missing_ok=True);raise
        else:
            with self.store_type(p) as s:rows=s.history()
        self.path=p;return self.rows(rows)
    def rows(self,rows):
        hashes=[r["row_hash"] for r in rows]
        self.box.configure(values=hashes);self.choice.set(hashes[-1] if hashes else "")
        self.display(dict(database=str(self.path),head=hashes[-1] if hashes else None,
            revisions=[{k:r[k] for k in ("dossier_id","revision","row_hash")} for r in rows]))
        return rows
    def refresh(self):
        with self.store_type(self.require()) as s:return self.rows(s.history())
    def open(self):
        p=filedialog.askopenfilename(parent=self.ui.root,filetypes=[("SQLite","*.db *.sqlite3")])
        if p:return self.load_path(p)
    def create(self):
        p=filedialog.asksaveasfilename(parent=self.ui.root,defaultextension=".sqlite3")
        if p:return self.load_path(p,create=True)
    def save_path(self,path):
        with self.store_type(self.require()) as s:r=s.save(read_json(path));rows=s.history()
        self.rows(rows);self.choice.set(r["row_hash"]);self.display(r["result"]);return r
    def save(self):
        p=filedialog.askopenfilename(parent=self.ui.root,filetypes=[("JSON","*.json")])
        if p:return self.save_path(p)
    def show(self):
        with self.store_type(self.require()) as s:r=next((r for r in s.history() if r["row_hash"]==self.choice.get()),None)
        if r is None:raise ValueError("Seleccione revision "+self.model)
        self.display(r["result"]);return r
    def source_list(self):
        with self.store_type(self.require()) as s:return self.display(self.checklist_fn(s,self.choice.get()))
    def export(self):
        p=filedialog.asksaveasfilename(parent=self.ui.root,defaultextension=".json")
        if p:
            with self.store_type(self.require()) as s:return s.export(self.choice.get(),p)
    def export_list(self):
        p=filedialog.asksaveasfilename(parent=self.ui.root,defaultextension=".json")
        if p:
            r=self.source_list();write_new(p,canonical(r).encode("utf-8"));return r
    def backup(self):
        p=filedialog.asksaveasfilename(parent=self.ui.root,defaultextension=".json")
        if p:
            r=self.backup_fn(self.require(),p);self.display(dict(revisions=len(r["rows"]),archive_sha256=r["archive_sha256"],encrypted=False));return r
    def verify(self):
        p=filedialog.askopenfilename(parent=self.ui.root,filetypes=[("JSON","*.json")])
        if p:
            r=self.verify_fn(p);self.display(dict(revisions=len(r["rows"]),archive_sha256=r["archive_sha256"],encrypted=False));return r
    def restore(self):
        p=filedialog.askopenfilename(parent=self.ui.root,filetypes=[("JSON","*.json")])
        if p:
            dest=filedialog.asksaveasfilename(parent=self.ui.root,defaultextension=".sqlite3")
            if dest:
                r=self.restore_fn(p,dest);self.load_path(dest);return r


class M3Panel(M2Panel):
    from fede_m3_dossier420 import M3Store as store_type
    from fede_m3_dossier420 import backup as _backup,restore as _restore,verify_archive as _verify,checklist as _checklist
    backup_fn=staticmethod(_backup)
    restore_fn=staticmethod(_restore)
    verify_fn=staticmethod(_verify)
    checklist_fn=staticmethod(_checklist)
    model='M3'
    description='Agosto: revision de retroceso. Confirmacion 30s separada del contexto. Sin ejecucion.'

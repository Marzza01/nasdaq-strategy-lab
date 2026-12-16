"""Existing journal UI plus partial fills, revision history and joint backup."""
import argparse
from pathlib import Path
import tkinter as tk
from tkinter import ttk,filedialog,messagebox,simpledialog
from fede_local_journal_review_ui import ReviewJournalUI,ChartAssets,DEFAULT_ROOT,JOURNAL_DB,OPP_DB
from fede_local_journal_store import JournalStore,canonical
from fede_local_chart_journal_ui import ChartOpportunityUI
from fede_local_journal_bundle import backup as backup_bundle,verify as verify_bundle,restore as restore_bundle
from fede_local_opportunity_store import OpportunityStore
from fede_local_journal_ui import pretty,strict_json
from fede_partial_journal_store import PartialJournal,decode,verified
from fede_joint_journal_backup import backup,verify,restore
from fede_partial_journal_lifecycle import read_packet,reconcile_saved
from fede_local_journal_backup import write_new

MAX_INPUT=2*1024*1024
def read_record(path):
    with Path(path).open("rb") as f:b=f.read(MAX_INPUT+1)
    if len(b)>MAX_INPUT:raise ValueError("Partial input too large")
    return decode(strict_json(b.decode("utf-8-sig")))

class IntegratedJournalUI(ReviewJournalUI):
    def __init__(self,root,store,assets,opportunities,*,companion_path,legacy_path,assets_path):
        super().__init__(root,store,assets,opportunities)
        self.companion_path=Path(companion_path);self.legacy_path=Path(legacy_path);self.assets_path=Path(assets_path)
        self.partial_record=None;self.partial_rows={}
        page=ttk.Frame(self.tabs,padding=10);self.tabs.add(page,text="Fills parciales")
        ttk.Label(page,text="Registros aportados; P&L separado del diario principal. Revisiones y evidencia conservadas.").pack(anchor="w")
        actions=ttk.Frame(page);actions.pack(fill="x")
        for label,fn in (("Actualizar",self.refresh_partial),("Importar JSON",self.import_partial),("Editor guiado",self.open_guided_partial),("Guardar revision",self.save_partial),("Historial",self.show_history)):
            ttk.Button(actions,text=label,command=lambda f=fn:self.attempt(f)).pack(side="left",padx=3)
        f=ttk.Frame(page);f.pack(fill="x",pady=4);f.columnconfigure(1,weight=1)
        self.partial_choice=tk.StringVar(root);self.partial_revision=tk.StringVar(root,value="0");self.partial_reason=tk.StringVar(root)
        for i,(label,var) in enumerate((("Operacion",self.partial_choice),("Revision esperada",self.partial_revision),("Motivo de revision",self.partial_reason))):
            ttk.Label(f,text=label).grid(row=i,column=0,sticky="w")
            w=ttk.Combobox(f,textvariable=var,state="readonly") if i==0 else ttk.Entry(f,textvariable=var)
            w.grid(row=i,column=1,sticky="ew",pady=2)
            if i==0:self.partial_box=w;w.bind("<<ComboboxSelected>>",lambda e:self.attempt(self.show_history))
        self.partial_summary=ttk.Label(page,text="Sin consulta.");self.partial_summary.pack(anchor="w")
        self.partial_text=self.text_panel(page,readonly=True)
        self.add_partial_be_actions(page)
        self.add_partial_multi_risk_actions(page)
        actions=ttk.Frame(page);actions.pack(fill="x")
        for label,fn in (("Respaldo conjunto",self.backup_joint),("Verificar respaldo",self.verify_joint),("Restaurar a carpeta nueva",self.restore_joint)):
            ttk.Button(actions,text=label,command=lambda f=fn:self.attempt(f)).pack(side="left",padx=3)
        self.opportunity_assets=assets
        self.opportunity_window=None
        self.opportunity_editor=None
        self.opportunity_path=Path(opportunities.conn.execute("PRAGMA database_list").fetchone()[2])
        page=ttk.Frame(self.tabs,padding=10);self.tabs.add(page,text="Oportunidades")
        ttk.Label(page,text="Journal de oportunidades: registros por origen, graficos y revisiones. Sin P&L combinado.").pack(anchor="w")
        ttk.Label(page,text="Los respaldos contienen registros guardados; los borradores no se incluyen.").pack(anchor="w")
        actions=ttk.Frame(page);actions.pack(fill="x",pady=6)
        for label,fn in (("Abrir editor",self.open_opportunities),("Respaldar",self.backup_opportunities),("Verificar",self.verify_opportunities),("Restaurar",self.restore_opportunities)):
            ttk.Button(actions,text=label,command=lambda f=fn:self.attempt(f)).pack(side="left",padx=3)
        self.opportunity_output=self.text_panel(page,readonly=True)
        self.lifecycle_result=None;self.lifecycle_packet=None
        page=ttk.Frame(self.tabs,padding=10);self.tabs.add(page,text="Riesgo y sesion")
        ttk.Label(page,text="Conciliacion retrospectiva con plan, fills guardados y ledger aportado. No autoriza ordenes.").pack(anchor="w")
        actions=ttk.Frame(page);actions.pack(fill="x",pady=6)
        for label,fn in (("Importar conciliacion JSON",self.import_lifecycle),("Exportar revision",self.export_lifecycle)):
            ttk.Button(actions,text=label,command=lambda f=fn:self.attempt(f)).pack(side="left",padx=3)
        self.lifecycle_summary=ttk.Label(page,text="Sin conciliacion valida");self.lifecycle_summary.pack(anchor="w")
        self.lifecycle_output=self.text_panel(page,readonly=True)
        self.m1_pair=None
        page=ttk.Frame(self.tabs,padding=10);self.tabs.add(page,text="Expedientes M1")
        ttk.Label(page,text="Expedientes de revision local, vinculados al observador. No autoriza operaciones.").pack(anchor="w")
        actions=ttk.Frame(page);actions.pack(fill="x",pady=6)
        for label,fn in (("Abrir par JSON",self.open_m1_pair),("Guardar expediente JSON",self.save_m1_request),("Actualizar",self.refresh_m1),("Exportar seleccionado",self.export_m1_selected),("Lista fuente",self.show_m1_checklist),("Exportar lista",self.export_m1_checklist),("Revisar condiciones",self.revise_m1_conditions)):
            ttk.Button(actions,text=label,command=lambda f=fn:self.attempt(f)).pack(side="left",padx=3)
        self.m1_poi_state=None
        actions=ttk.Frame(page);actions.pack(fill="x",pady=4)
        for label,fn in (("Revisar POI local",lambda:self.import_m1_poi(False)),("Revisar POI historico",lambda:self.import_m1_poi(True)),("Exportar revision POI",self.export_m1_poi),("Cronologia bloques",self.show_m1_block_replay)):
            ttk.Button(actions,text=label,command=lambda f=fn:self.attempt(f)).pack(side="left",padx=3)
        actions=ttk.Frame(page);actions.pack(fill="x",pady=4)
        for label,fn in (("Objetivos TP",self.show_m1_objectives),("Comparar TP",self.review_m1_target_offset),("Exportar comparacion TP",self.export_m1_target_offset)):
            ttk.Button(actions,text=label,command=lambda f=fn:self.attempt(f)).pack(side="left",padx=3)
        actions=ttk.Frame(page);actions.pack(fill="x",pady=4)
        for label,fn in (("Cronologia SL",self.review_m1_stop),("Exportar cronologia SL",self.export_m1_stop)):
            ttk.Button(actions,text=label,command=lambda f=fn:self.attempt(f)).pack(side="left",padx=3)
        ttk.Label(page,text="Seleccione el expediente y aporte la seleccion JSON. Exportaciones privadas, no cifradas.",wraplength=850).pack(anchor="w")
        self.m1_choice=tk.StringVar(root)
        self.m1_box=ttk.Combobox(page,textvariable=self.m1_choice,state="readonly");self.m1_box.pack(fill="x")
        self.m1_output=self.text_panel(page,readonly=True)
        self.m1_choice.trace_add("write",lambda *args:self.invalidate_m1_poi())
        self.october_path=None
        page=ttk.Frame(self.tabs,padding=10);self.tabs.add(page,text="Expedientes octubre")
        ttk.Label(page,text="Perfil independiente. Datos y expedientes privados; sin resultados combinados con agosto.").pack(anchor="w")
        actions=ttk.Frame(page);actions.pack(fill="x",pady=6)
        for label,fn in (("Abrir",self.open_october),("Crear",self.create_october),("Guardar JSON",self.save_october),("Actualizar",self.refresh_october),("Ver",self.show_october),("Exportar",self.export_october)):
            ttk.Button(actions,text=label,command=lambda f=fn:self.attempt(f)).pack(side="left",padx=3)
        self.october_choice=tk.StringVar(root)
        self.october_box=ttk.Combobox(page,textvariable=self.october_choice,state="readonly");self.october_box.pack(fill="x")
        self.october_output=self.text_panel(page,readonly=True)
        actions=ttk.Frame(page);actions.pack(fill="x",pady=6)
        for label,fn in (("Respaldar privado",self.backup_october),("Verificar respaldo",self.verify_october),("Restaurar a archivo nuevo",self.restore_october)):
            ttk.Button(actions,text=label,command=lambda f=fn:self.attempt(f)).pack(side="left",padx=3)

        from fede_m2_dossier_panel import M2Panel,M3Panel
        self.m2_panel=M2Panel(self)
        self.m3_panel=M3Panel(self)
        from fede_august_session_panel423 import AugustSessionPanel
        self.august_session_panel=AugustSessionPanel(self)
        from fede_october_full_panel460 import FullOctoberPanel
        self.full_october_panel=FullOctoberPanel(self)

    def load_october_path(self,path,create=False):
        from fede_october_dossier413 import OctoberStore
        p=Path(path).resolve()
        if create:
            write_new(p,b"")
            try:
                with OctoberStore(p,create=True) as store:rows=store.history()
            except BaseException:p.unlink(missing_ok=True);raise
        else:
            with OctoberStore(p) as store:rows=store.history()
        self.october_path=p
        return self.show_october_rows(rows)

    def show_october_rows(self,rows):
        values=[r["row_hash"] for r in rows]
        self.october_box.configure(values=values);self.october_choice.set(values[-1] if values else "")
        self.put(self.october_output,pretty(dict(database=str(self.october_path),head=values[-1] if values else None,
            revisions=[dict(dossier_id=r["dossier_id"],revision=r["revision"],row_hash=r["row_hash"]) for r in rows])))
        return rows

    def open_october(self):
        p=filedialog.askopenfilename(parent=self.root,filetypes=[("SQLite","*.db *.sqlite3"),("Todos","*")])
        if p:return self.load_october_path(p)

    def create_october(self):
        p=filedialog.asksaveasfilename(parent=self.root,defaultextension=".sqlite3")
        if p:return self.load_october_path(p,create=True)

    def require_october(self):
        if self.october_path is None:raise ValueError("Abra o cree una base de octubre")
        return self.october_path

    def refresh_october(self):
        from fede_october_dossier413 import OctoberStore
        with OctoberStore(self.require_october()) as store:rows=store.history()
        return self.show_october_rows(rows)

    def save_october_path(self,path):
        from fede_october_dossier413 import OctoberStore,read_json
        with OctoberStore(self.require_october()) as store:
            r=store.save(read_json(path));rows=store.history()
        self.show_october_rows(rows);self.october_choice.set(r["row_hash"])
        self.put(self.october_output,pretty(r["result"]));return r

    def save_october(self):
        p=filedialog.askopenfilename(parent=self.root,filetypes=[("JSON","*.json")])
        if p:return self.save_october_path(p)

    def show_october(self):
        from fede_october_dossier413 import OctoberStore
        with OctoberStore(self.require_october()) as store:rows=store.history()
        r=next((r for r in rows if r["row_hash"]==self.october_choice.get()),None)
        if r is None:raise ValueError("Seleccione una revision")
        self.put(self.october_output,pretty(r["result"]));return r

    def export_october(self):
        from fede_october_dossier413 import OctoberStore
        p=filedialog.asksaveasfilename(parent=self.root,defaultextension=".json")
        if p:
            with OctoberStore(self.require_october()) as store:return store.export(self.october_choice.get(),p)

    def backup_october(self):
        from fede_october_dossier413 import backup
        p=filedialog.asksaveasfilename(parent=self.root,defaultextension=".json")
        if p:
            r=backup(self.require_october(),p);self.put(self.october_output,pretty(dict(revisions=len(r["rows"]),archive_sha256=r["archive_sha256"],encrypted=False)));return r

    def verify_october(self):
        from fede_october_dossier413 import verify_archive
        p=filedialog.askopenfilename(parent=self.root,filetypes=[("JSON","*.json")])
        if p:
            r=verify_archive(p);self.put(self.october_output,pretty(dict(revisions=len(r["rows"]),archive_sha256=r["archive_sha256"],encrypted=False)));return r

    def restore_october(self):
        from fede_october_dossier413 import restore
        p=filedialog.askopenfilename(parent=self.root,filetypes=[("JSON","*.json")])
        if p:
            dest=filedialog.asksaveasfilename(parent=self.root,defaultextension=".sqlite3")
            if dest:
                r=restore(p,dest);self.load_october_path(dest);return r




    def load_m1_pair(self,path):
        self.invalidate_m1_poi()
        from fede_m1_review_workflow import read_packet,open_pair,list_reviews
        self.m1_pair=None;self.m1_choice.set("");self.m1_box.configure(values=());self.put(self.m1_output,"")
        p=Path(path).resolve();q=read_packet(p)
        if set(q)!={"observer","evidence","config"}:raise ValueError("Manifiesto de par M1 invalido")
        observer=(p.parent/q["observer"]).resolve();evidence=(p.parent/q["evidence"]).resolve()
        with open_pair(observer,evidence,q["config"],create=True) as e:rows=list_reviews(e)
        self.m1_pair=(observer,evidence,q["config"])
        return self.show_m1_rows(rows)

    def show_m1_rows(self,rows):
        self.invalidate_m1_poi()
        ids=[r["row_hash"] for r in rows];self.m1_box.configure(values=ids)
        self.m1_choice.set(ids[-1] if ids else "")
        self.put(self.m1_output,pretty(rows));return rows

    def open_m1_pair(self):
        path=filedialog.askopenfilename(parent=self.root,filetypes=[("JSON","*.json")])
        if path:return self.load_m1_pair(path)

    def refresh_m1(self):
        from fede_m1_review_workflow import open_pair,list_reviews
        if self.m1_pair is None:raise ValueError("Abra un par M1 primero")
        with open_pair(*self.m1_pair) as e:rows=list_reviews(e)
        return self.show_m1_rows(rows)

    def save_m1_path(self,path):
        from fede_m1_review_workflow import read_packet,open_pair,save_review,list_reviews
        if self.m1_pair is None:raise ValueError("Abra un par M1 primero")
        with open_pair(*self.m1_pair) as e:
            r=save_review(e,read_packet(path));rows=list_reviews(e)
        self.show_m1_rows(rows);self.m1_choice.set(r["row_hash"])
        self.put(self.m1_output,pretty(r["result"]));return r

    def save_m1_request(self):
        path=filedialog.askopenfilename(parent=self.root,filetypes=[("JSON","*.json")])
        if path:return self.save_m1_path(path)

    def export_m1_selected(self):
        from fede_m1_review_workflow import open_pair,export_review
        if self.m1_pair is None or not self.m1_choice.get():raise ValueError("Seleccione un expediente guardado")
        path=filedialog.asksaveasfilename(parent=self.root,defaultextension=".json",filetypes=[("JSON","*.json")])
        if path:
            with open_pair(*self.m1_pair) as e:return export_review(e,self.m1_choice.get(),path)

    def revise_m1_path(self,path):
        from fede_m1_review_workflow import open_pair,read_packet,list_reviews
        from fede_m1_condition_revision import save
        if self.m1_pair is None or not self.m1_choice.get():raise ValueError("Seleccione un expediente guardado")
        request=read_packet(path)
        if request.get("parent_row_hash")!=self.m1_choice.get():raise ValueError("La revision no corresponde al expediente seleccionado")
        with open_pair(*self.m1_pair) as e:r=save(e,request);rows=list_reviews(e)
        self.show_m1_rows(rows);self.m1_choice.set(r["row_hash"]);self.show_m1_checklist();return r

    def revise_m1_conditions(self):
        path=filedialog.askopenfilename(parent=self.root,filetypes=[("JSON","*.json")])
        if path:return self.revise_m1_path(path)

    def show_m1_checklist(self):
        self.invalidate_m1_poi()
        from fede_m1_review_workflow import open_pair
        from fede_m1_source_checklist import from_store
        if self.m1_pair is None or not self.m1_choice.get():raise ValueError("Seleccione un expediente guardado")
        with open_pair(*self.m1_pair) as e:r=from_store(e,self.m1_choice.get())
        self.put(self.m1_output,pretty(r));return r

    def export_m1_checklist(self):
        from fede_m1_review_workflow import open_pair
        from fede_m1_source_checklist import export
        if self.m1_pair is None or not self.m1_choice.get():raise ValueError("Seleccione un expediente guardado")
        path=filedialog.asksaveasfilename(parent=self.root,defaultextension=".json",filetypes=[("JSON","*.json")])
        if path:
            with open_pair(*self.m1_pair) as e:return export(e,self.m1_choice.get(),path)

    def show_m1_block_replay(self):
        self.invalidate_m1_poi()
        self.put(self.m1_output,"")
        from fede_m1_review_workflow import open_pair,read_block_replay
        if self.m1_pair is None or not self.m1_choice.get():raise ValueError("Seleccione un expediente guardado")
        with open_pair(*self.m1_pair) as e:r=read_block_replay(e,self.m1_choice.get())
        self.put(self.m1_output,pretty(r));return r

    def show_m1_objectives(self):
        from fede_m1_review_workflow import open_pair,list_objectives
        self.invalidate_m1_poi();self.put(self.m1_output,"")
        if self.m1_pair is None:raise ValueError("Abra un par M1 primero")
        with open_pair(*self.m1_pair) as e:r=list_objectives(e)
        self.put(self.m1_output,pretty(r));return r

    def review_m1_target_offset(self):
        from fede_m1_review_workflow import open_pair
        from fede_m1_target_offset_review import from_store
        if self.m1_pair is None:raise ValueError("Abra un par M1 primero")
        row=simpledialog.askstring("Comparar TP","Identificador de fila del objetivo (catalogo Objetivos TP)",parent=self.root)
        if not row:return
        self.invalidate_m1_poi();self.put(self.m1_output,"")
        with open_pair(*self.m1_pair) as e:r=from_store(store=e,row_hash=row.strip())
        self.put(self.m1_output,pretty(r));return r

    def export_m1_target_offset(self):
        from fede_m1_review_workflow import open_pair
        from fede_m1_target_offset_review import export
        if self.m1_pair is None:raise ValueError("Abra un par M1 primero")
        row=simpledialog.askstring("Exportar comparacion TP","Identificador de fila del objetivo (catalogo Objetivos TP)",parent=self.root)
        if not row:return
        path=filedialog.asksaveasfilename(parent=self.root,defaultextension=".json",filetypes=[("JSON","*.json")])
        if not path:return
        with open_pair(*self.m1_pair) as e:return export(store=e,row_hash=row.strip(),destination=path)

    def review_m1_stop(self):
        from fede_m1_review_workflow import open_pair
        from fede_m1_stop_attachment import from_store
        pair=self.m1_pair
        if pair is None:raise ValueError("Abra un par M1 primero")
        row=simpledialog.askstring("Cronologia SL","Identificador de fila del objetivo (catalogo Objetivos TP)",parent=self.root)
        if row is None:return
        self.invalidate_m1_poi();self.put(self.m1_output,"")
        if not row.strip() or self.m1_pair!=pair:raise ValueError("Seleccion invalida o par cambiado")
        with open_pair(*pair) as e:r=from_store(store=e,row_hash=row.strip())
        self.put(self.m1_output,pretty(r));return r

    def export_m1_stop(self):
        from fede_m1_review_workflow import open_pair
        from fede_m1_stop_attachment import export
        pair=self.m1_pair
        if pair is None:raise ValueError("Abra un par M1 primero")
        row=simpledialog.askstring("Exportar cronologia SL","Identificador de fila del objetivo (catalogo Objetivos TP)",parent=self.root)
        if row is None:return
        if not row.strip() or self.m1_pair!=pair:raise ValueError("Seleccion invalida o par cambiado")
        path=filedialog.asksaveasfilename(parent=self.root,defaultextension=".json",filetypes=[("JSON","*.json")])
        if not path:return
        if self.m1_pair!=pair:raise ValueError("El par cambio; revise de nuevo")
        with open_pair(*pair) as e:return export(store=e,row_hash=row.strip(),destination=path)

    def invalidate_m1_poi(self):
        self.m1_poi_state=None

    def load_m1_poi(self,path,expanded=False):
        from fede_m1_review_workflow import read_packet,open_pair
        from fede_m1_selected_poi464 import from_store as local
        from fede_m1_expanded_poi465 import from_store as historical
        self.invalidate_m1_poi()
        self.put(self.m1_output,"")
        if self.m1_pair is None or not self.m1_choice.get():raise ValueError("Seleccione un expediente guardado")
        q=read_packet(path)
        selected=q.get("selection") if expanded and isinstance(q,dict) else q
        if not isinstance(selected,dict) or selected.get("row_hash")!=self.m1_choice.get():
            raise ValueError("La seleccion POI no corresponde al expediente")
        with open_pair(*self.m1_pair) as e:r=(historical if expanded else local)(e,q)
        self.put(self.m1_output,pretty(r))
        self.m1_poi_state=(self.m1_pair,self.m1_choice.get(),expanded,q,r)
        return r

    def import_m1_poi(self,expanded):
        path=filedialog.askopenfilename(parent=self.root,filetypes=[("JSON","*.json")])
        if path:return self.load_m1_poi(path,expanded)

    def export_m1_poi_path(self,path):
        from fede_m1_review_workflow import open_pair
        from fede_m1_selected_poi464 import from_store as local
        from fede_m1_expanded_poi465 import from_store as historical
        if self.m1_poi_state is None:raise ValueError("Revise un POI primero")
        pair,anchor,expanded,q,previous=self.m1_poi_state
        self.invalidate_m1_poi()
        if pair!=self.m1_pair or anchor!=self.m1_choice.get():raise ValueError("La seleccion cambio")
        with open_pair(*pair) as e:r=(historical if expanded else local)(e,q)
        if r!=previous:raise ValueError("Evidencia cambiada; revise de nuevo")
        write_new(path,canonical(r).encode("utf-8"))
        self.m1_poi_state=(pair,anchor,expanded,q,r)
        return r

    def export_m1_poi(self):
        if self.m1_poi_state is None:raise ValueError("Revise un POI primero")
        path=filedialog.asksaveasfilename(parent=self.root,defaultextension=".json",filetypes=[("JSON","*.json")])
        if path:return self.export_m1_poi_path(path)

    def load_lifecycle(self,path):
        self.lifecycle_result=None;self.lifecycle_packet=None
        self.lifecycle_summary.configure(text="Sin conciliacion valida")
        self.put(self.lifecycle_output,"")
        if not self.companion_path.is_file():raise ValueError("Diario parcial inexistente")
        packet=read_packet(path)
        with self.companion() as j:r=reconcile_saved(journal=j,packet=packet)
        self.lifecycle_result=r;self.lifecycle_packet=packet
        self.lifecycle_summary.configure(text="Revision "+str(r["revision"])+" | Conciliacion de evidencia aportada")
        self.put(self.lifecycle_output,pretty(r));return r

    def import_lifecycle(self):
        path=filedialog.askopenfilename(parent=self.root,filetypes=[("JSON","*.json")])
        if path:self.load_lifecycle(path)

    def export_lifecycle(self):
        if self.lifecycle_result is None:raise ValueError("Realice una conciliacion primero")
        path=filedialog.asksaveasfilename(parent=self.root,defaultextension=".json",filetypes=[("JSON","*.json")])
        if not path:return
        with self.companion() as j:r=reconcile_saved(journal=j,packet=self.lifecycle_packet)
        if r!=self.lifecycle_result:raise ValueError("Evidencia cambiada; vuelva a conciliar")
        return write_new(path,canonical(r).encode("utf-8"))

    def open_opportunities(self):
        if self.opportunity_window is not None and self.opportunity_window.winfo_exists():
            self.opportunity_window.lift()
            return self.opportunity_editor
        window=tk.Toplevel(self.root)
        try:
            editor=ChartOpportunityUI(window,self.opportunities,self.opportunity_assets)
        except BaseException:
            window.destroy()
            raise
        self.opportunity_window=window;self.opportunity_editor=editor
        return editor

    def backup_opportunities(self):
        path=filedialog.asksaveasfilename(parent=self.root,defaultextension=".zip",filetypes=[("ZIP","*.zip")])
        if path:
            r=backup_bundle(kind="opportunities",source=self.opportunity_path,assets=self.assets_path,destination=path)
            self.put(self.opportunity_output,pretty(r));return r

    def verify_opportunities(self):
        path=filedialog.askopenfilename(parent=self.root,filetypes=[("ZIP","*.zip")])
        if path:
            r=verify_bundle(kind="opportunities",archive=path)
            self.put(self.opportunity_output,pretty(r));return r

    def restore_opportunities(self):
        path=filedialog.askopenfilename(parent=self.root,filetypes=[("ZIP","*.zip")])
        if not path:return
        parent=filedialog.askdirectory(parent=self.root)
        if not parent:return
        name=simpledialog.askstring("Carpeta nueva","Nombre de carpeta (no existente)",parent=self.root)
        if not name:return
        if Path(name).name!=name or name in (".","..") or ":" in name:raise ValueError("Nombre de carpeta invalido")
        r=restore_bundle(kind="opportunities",archive=path,destination=Path(parent)/name)
        self.put(self.opportunity_output,pretty(r));return r

    def close(self):
        if not self.confirm_discard():return
        if self.partial_record is not None and not messagebox.askyesno("Fill sin guardar","Descartar el fill importado?",parent=self.root):return
        if self.opportunity_window is not None and self.opportunity_window.winfo_exists():
            if not self.opportunity_editor.confirm_discard():return
        guided=getattr(self,"guided_partial",None)
        if guided is not None and guided.window.winfo_exists() and not guided.confirm_discard():return
        self.root.destroy()

    def open_guided_partial(self):
        from fede_partial_guided_editor499 import GuidedPartialEditor
        old=getattr(self,"guided_partial",None)
        if old is not None and old.window.winfo_exists():
            old.window.lift();return old
        self.guided_partial=GuidedPartialEditor(self)
        return self.guided_partial
    def companion(self):
        return PartialJournal(self.companion_path,self.legacy_path)
    def refresh_partial(self):
        self.partial_rows={};self.partial_box.configure(values=[]);self.partial_choice.set("")
        self.partial_summary.configure(text="Sin consulta valida.")
        self.put(self.partial_text,"")
        if not self.companion_path.is_file():
            self.partial_summary.configure(text="Sin diario parcial; importe un registro para crearlo.");return
        with self.companion() as j:r=j.inventory()
        for x in r["partial_latest"]:
            tid=x["input"]["trade_id"]
            self.partial_rows[tid]=x
        self.partial_box.configure(values=list(self.partial_rows))
        self.partial_summary.configure(text=f'Parciales: {len(self.partial_rows)} | Alertas: {len(r["warnings"])} | Sin P&L combinado')
        self.put(self.partial_text,pretty(r["warnings"]))
        return r
    def load_partial(self,path):
        self.partial_record=None
        record=read_record(path);_,review=verified(record)
        tid=record["trade_id"];n=0
        if self.companion_path.is_file():
            with self.companion() as j:n=len(j.history(tid))
        self.partial_record=record
        self.partial_revision.set(str(n));self.partial_reason.set("")
        self.put(self.partial_text,pretty(review))
        return review
    def import_partial(self):
        path=filedialog.askopenfilename(parent=self.root,filetypes=[("JSON","*.json")])
        if path:self.load_partial(path)
    def save_partial(self):
        if self.partial_record is None:raise ValueError("Importe un registro primero")
        with self.companion() as j:
            row=j.save(record=self.partial_record,expected_revision=int(self.partial_revision.get()),revision_reason=self.partial_reason.get() or None)
        self.partial_record=None;self.refresh_partial()
        self.partial_choice.set(row["input"]["trade_id"]);self.show_history()
        return row
    def show_history(self):
        tid=self.partial_choice.get()
        if not tid or not self.companion_path.is_file():raise ValueError("Seleccione una operacion guardada")
        with self.companion() as j:rows=j.history(tid)
        self.put(self.partial_text,pretty(rows))
        return rows
    def add_partial_be_actions(self,page):
        actions=ttk.Frame(page);actions.pack(fill="x",pady=4)
        for label,fn in (("Comparar Break Even",self.show_partial_break_even),("Exportar Break Even",self.export_partial_break_even)):
            ttk.Button(actions,text=label,command=lambda f=fn:self.attempt(f)).pack(side="left",padx=3)

    def partial_be_selection(self):
        if self.partial_record is not None:raise ValueError("Guarde o descarte el borrador importado primero")
        tid=self.partial_choice.get();row=self.partial_rows.get(tid)
        if not row or not self.companion_path.is_file() or not self.legacy_path.is_file():
            raise ValueError("Seleccione una operacion guardada; actualice la lista")
        return tid,row["row_hash"],self.companion_path,self.legacy_path

    def show_partial_break_even(self):
        from fede_saved_fifo_break_even import from_store
        if self.partial_record is not None:raise ValueError("Guarde o descarte el borrador importado primero")
        self.put(self.partial_text,"");self.partial_summary.configure(text="Sin comparacion BE valida.")
        tid,row,_,_=self.partial_be_selection()
        with self.companion() as j:r=from_store(journal=j,trade_id=tid,row_hash=row)
        self.put(self.partial_text,pretty(r))
        self.partial_summary.configure(text="BE hipotetico | Stop inicial declarado, no stop vigente | Sin ejecucion")
        return r

    def export_partial_break_even(self):
        from fede_saved_fifo_break_even import export
        selected=self.partial_be_selection()
        path=filedialog.asksaveasfilename(parent=self.root,defaultextension=".json",filetypes=[("JSON","*.json")])
        if not path:return
        if self.partial_be_selection()!=selected:raise ValueError("La seleccion cambio; revise de nuevo")
        tid,row,_,_=selected
        with self.companion() as j:return export(journal=j,trade_id=tid,row_hash=row,destination=path)

    def add_partial_multi_risk_actions(self,page):
        actions=ttk.Frame(page);actions.pack(fill="x",pady=4)
        for label,fn in (("Catalogo riesgo multiorden",self.show_partial_multi_risk_catalog),("Comparar riesgo multiorden",self.show_partial_multi_risk),("Exportar riesgo multiorden",self.export_partial_multi_risk)):
            ttk.Button(actions,text=label,command=lambda f=fn:self.attempt(f)).pack(side="left",padx=3)

    def partial_multi_risk_context(self):
        if self.partial_record is not None:raise ValueError("Guarde o descarte el borrador importado primero")
        if not self.companion_path.is_file() or not self.legacy_path.is_file():raise ValueError("Diarios existentes requeridos")
        return self.companion_path.resolve(),self.legacy_path.resolve()

    def show_partial_multi_risk_catalog(self):
        self.partial_multi_risk_context()
        self.put(self.partial_text,"");self.partial_summary.configure(text="Sin catalogo valido.")
        with self.companion() as j:rows=j.inventory()["partial_latest"]
        groups={}
        for row in rows:
            q=row["input"];key=(q["day"],q["session"],q["as_of"])
            groups.setdefault(key,[]).append(dict(trade_id=q["trade_id"],row_hash=row["row_hash"]))
        r=dict(groups=[dict(day=d,session=s,as_of=c,selections=sorted(items,key=lambda x:x["trade_id"])) for (d,s,c),items in sorted(groups.items())],
               selection_fields=["account_scope","scope_evidence_ref","as_of","selections"],
               instructions="Prepare JSON con alcance y evidencia declarados, corte comun y al menos dos selecciones del mismo grupo. No combina diario principal.")
        self.put(self.partial_text,pretty(r));self.partial_summary.configure(text="Catalogo de revisiones guardadas | Alcance de cuenta no autenticado")
        return r

    def choose_partial_multi_risk(self):
        from fede_saved_multi_order_risk import read_selection
        context=self.partial_multi_risk_context()
        path=filedialog.askopenfilename(parent=self.root,filetypes=[("JSON","*.json")])
        if not path:return None
        if self.partial_multi_risk_context()!=context:raise ValueError("Los diarios cambiaron; revise de nuevo")
        return context,read_selection(path)

    def show_partial_multi_risk(self):
        from fede_saved_multi_order_risk import from_store
        self.partial_multi_risk_context()
        self.put(self.partial_text,"");self.partial_summary.configure(text="Sin comparacion multiorden valida.")
        chosen=self.choose_partial_multi_risk()
        if chosen is None:return
        context,packet=chosen
        if self.partial_multi_risk_context()!=context:raise ValueError("Los diarios cambiaron; revise de nuevo")
        with self.companion() as j:r=from_store(journal=j,**packet)
        self.put(self.partial_text,pretty(r));self.partial_summary.configure(text="Riesgo hipotetico bruto | Subconjunto seleccionado | Sin ejecucion")
        return r

    def export_partial_multi_risk(self):
        from fede_saved_multi_order_risk import export
        chosen=self.choose_partial_multi_risk()
        if chosen is None:return
        context,packet=chosen
        path=filedialog.asksaveasfilename(parent=self.root,defaultextension=".json",filetypes=[("JSON","*.json")])
        if not path:return
        if self.partial_multi_risk_context()!=context:raise ValueError("Los diarios cambiaron; revise de nuevo")
        with self.companion() as j:return export(journal=j,**packet,destination=path)

    def backup_joint(self):
        path=filedialog.asksaveasfilename(parent=self.root,defaultextension=".zip",filetypes=[("ZIP","*.zip")])
        if path:
            r=backup(legacy=self.legacy_path,companion=self.companion_path,assets=self.assets_path,destination=path)
            self.put(self.partial_text,pretty(r));return r
    def verify_joint(self):
        path=filedialog.askopenfilename(parent=self.root,filetypes=[("ZIP","*.zip")])
        if path:
            r=verify(archive=path);self.put(self.partial_text,pretty(r));return r
    def restore_joint(self):
        path=filedialog.askopenfilename(parent=self.root,filetypes=[("ZIP","*.zip")])
        if not path:return
        parent=filedialog.askdirectory(parent=self.root)
        if not parent:return
        from tkinter import simpledialog
        name=simpledialog.askstring("Carpeta nueva","Nombre de carpeta (no existente)",parent=self.root)
        if not name:return
        if Path(name).name!=name or name in (".",".."):raise ValueError("Nombre de carpeta invalido")
        r=restore(archive=path,destination=Path(parent)/name)
        self.put(self.partial_text,pretty(r));return r

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--journal",type=Path,default=JOURNAL_DB);p.add_argument("--opportunities",type=Path,default=OPP_DB)
    p.add_argument("--assets",type=Path,default=DEFAULT_ROOT);p.add_argument("--partial",type=Path,required=True)
    a=p.parse_args()
    if not a.journal.is_file() or not a.opportunities.is_file():p.error("Existing journal and opportunities required")
    with JournalStore(a.journal) as j,OpportunityStore(a.opportunities) as o:
        root=tk.Tk();IntegratedJournalUI(root,j,ChartAssets(a.assets),o,companion_path=a.partial,legacy_path=a.journal,assets_path=a.assets);root.mainloop()
if __name__=="__main__":main()

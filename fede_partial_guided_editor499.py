"""Guided local partial-fill editor. Supplied records only; existing store/validator."""
from datetime import date,datetime
import tkinter as tk
from tkinter import ttk,messagebox
from fede_partial_journal_store import decode,verified
from fede_local_journal_store import canonical,digest
from fede_local_journal_ui import pretty

FIELDS=(('trade_id','ID operacion'),('order_id','ID orden'),('day','Fecha NY (AAAA-MM-DD)'),('session','Sesion'),('parent_revision','Revision padre'),('parent_row_hash','Hash padre'),
 ('as_of','Corte ISO con zona'),('side','Direccion'),('type','Tipo orden'),('requested_at','Solicitud ISO'),('limit_price','Precio limite (vacio market)'),('contracts','Cantidad orden'),('order_evidence','Evidencia orden'),
 ('initial_stop','Stop inicial (precio)'),('budget_usd','Presupuesto USD'),('estimated_exit_fee_per_contract','Comision salida USD/contrato'),('estimated_exit_slippage_ticks','Deslizamiento ticks'),('risk_known_at','Plan conocido ISO'),('risk_evidence','Evidencia plan'),('evidence_ref','Evidencia registro'),('notes','Notas'))
EVENT_FIELDS=(('fill_id','ID fill'),('kind','Tipo'),('at','Ejecucion ISO'),('known_at','Conocido ISO'),('price','Precio'),('contracts','Contratos'),('commission_usd','Comision total USD'),('evidence_ref','Evidencia fill'))
def integer(s):
    if not isinstance(s,str) or not s.strip().isdigit():raise ValueError('Entero no negativo requerido')
    return int(s)
def event_from_fields(v):
    return dict(fill_id=v['fill_id'].strip(),kind=v['kind'],fill=dict(at=v['at'].strip(),known_at=v['known_at'].strip(),price=v['price'].strip(),contracts=integer(v['contracts']),commission_usd=v['commission_usd'].strip(),evidence_ref=v['evidence_ref'].strip()))
def record_from_fields(v,events):
    if v['side'] not in ('Long','Short'):raise ValueError('Seleccione direccion')
    raw=dict(trade_id=v['trade_id'].strip(),order_id=v['order_id'].strip(),day=v['day'].strip(),session=v['session'].strip(),
        parent_revision=integer(v['parent_revision']),parent_row_hash=v['parent_row_hash'].strip(),as_of=v['as_of'].strip(),side=1 if v['side']=='Long' else -1,
        order=dict(type=v['type'],requested_at=v['requested_at'].strip(),limit_price=v['limit_price'].strip() or None,contracts=integer(v['contracts']),evidence_ref=v['order_evidence'].strip()),
        risk=dict(initial_stop=v['initial_stop'].strip(),budget_usd=v['budget_usd'].strip(),estimated_exit_fee_per_contract=v['estimated_exit_fee_per_contract'].strip(),estimated_exit_slippage_ticks=integer(v['estimated_exit_slippage_ticks']),known_at=v['risk_known_at'].strip(),evidence_ref=v['risk_evidence'].strip()),
        events=events,evidence_ref=v['evidence_ref'].strip(),notes=v['notes'].strip() or None)
    return decode(raw)
def flatten(raw):
    order=raw['order'];risk=raw['risk']
    v={k:raw[k] for k in ('trade_id','order_id','day','session','parent_revision','parent_row_hash','as_of','evidence_ref','notes')}
    v.update(side='Long' if raw['side']==1 else 'Short',type=order['type'],requested_at=order['requested_at'],limit_price=order['limit_price'],contracts=order['contracts'],order_evidence=order['evidence_ref'],
        initial_stop=risk['initial_stop'],budget_usd=risk['budget_usd'],estimated_exit_fee_per_contract=risk['estimated_exit_fee_per_contract'],estimated_exit_slippage_ticks=risk['estimated_exit_slippage_ticks'],risk_known_at=risk['known_at'],risk_evidence=risk['evidence_ref'])
    return {k:'' if val is None else str(val) for k,val in v.items()}
class GuidedPartialEditor:
    def __init__(self,ui):
        self.ui=ui;self.window=tk.Toplevel(ui.root);self.window.title('Fills parciales - registro manual MNQ')
        self.window.geometry('1100x760');self.window.protocol('WM_DELETE_WINDOW',self.close)
        self.vars={k:tk.StringVar(self.window) for k,_ in FIELDS}
        self.ev={k:tk.StringVar(self.window) for k,_ in EVENT_FIELDS}
        self.expected=tk.StringVar(self.window,value='0');self.reason=tk.StringVar(self.window)
        self.parents={};self.parent_choice=tk.StringVar(self.window);self.existing=tk.StringVar(self.window)
        self.events=[];self.preview_token=None;self.loaded_identity=None
        self.status=tk.StringVar(self.window,value='Seleccione padre y aporte datos. Sin ejecucion.')
        ttk.Label(self.window,textvariable=self.status,wraplength=1000).pack(fill='x')
        bar=ttk.Frame(self.window);bar.pack(fill='x')
        self.parent_box=ttk.Combobox(bar,textvariable=self.parent_choice,state='readonly',width=40);self.parent_box.pack(side='left')
        ttk.Button(bar,text='Vincular padre',command=lambda:ui.attempt(self.select_parent)).pack(side='left')
        self.existing_box=ttk.Combobox(bar,textvariable=self.existing,state='readonly',width=24);self.existing_box.pack(side='left')
        ttk.Button(bar,text='Cargar revision',command=lambda:ui.attempt(self.load_existing)).pack(side='left')
        ttk.Button(bar,text='Nuevo borrador',command=lambda:ui.attempt(self.new_draft)).pack(side='left')
        ttk.Button(bar,text='Actualizar listas',command=lambda:ui.attempt(self.refresh)).pack(side='left')
        f=ttk.Frame(self.window);f.pack(fill='x',padx=8)
        for i,(k,label) in enumerate(FIELDS):
            r,c=divmod(i,3);c*=2
            ttk.Label(f,text=label).grid(row=r,column=c,sticky='w')
            opts={'side':('Long','Short'),'type':('market','limit')}
            w=ttk.Combobox(f,textvariable=self.vars[k],values=opts[k],state='readonly',width=15) if k in opts else ttk.Entry(f,textvariable=self.vars[k],width=20)
            if k in ('day','session','parent_revision','parent_row_hash'):w.configure(state='readonly')
            w.grid(row=r,column=c+1,sticky='ew',padx=3,pady=2)
        for c in (1,3,5):f.columnconfigure(c,weight=1)
        box=ttk.LabelFrame(self.window,text='Fills aportados (agregar o reemplazar para aplicar; orden cronologico, hora ISO con offset)');box.pack(fill='x',padx=8)
        for i,(k,label) in enumerate(EVENT_FIELDS):
            r,c=divmod(i,4);c*=2
            ttk.Label(box,text=label).grid(row=r,column=c,sticky='w')
            w=ttk.Combobox(box,textvariable=self.ev[k],values=('entry','exit'),state='readonly',width=12) if k=='kind' else ttk.Entry(box,textvariable=self.ev[k],width=20)
            w.grid(row=r,column=c+1,sticky='ew',pady=2)
        actions=ttk.Frame(box);actions.grid(row=2,column=0,columnspan=8,sticky='w')
        for label,fn in (('Agregar fill',self.add),('Reemplazar seleccionado',self.replace),('Quitar seleccionado',self.remove)):
            ttk.Button(actions,text=label,command=lambda fn=fn:ui.attempt(fn)).pack(side='left')
        self.tree=ttk.Treeview(self.window,columns=('kind','at','price','qty','fee'),show='headings',height=5,selectmode='browse')
        for k in ('kind','at','price','qty','fee'):self.tree.heading(k,text=k);self.tree.column(k,width=150)
        self.tree.pack(fill='x',padx=8);self.tree.bind('<<TreeviewSelect>>',self.edit_selected)
        a=ttk.Frame(self.window);a.pack(fill='x',padx=8)
        ttk.Label(a,text='Revision esperada').pack(side='left');ttk.Entry(a,textvariable=self.expected,width=6,state='readonly').pack(side='left')
        ttk.Label(a,text='Motivo revision').pack(side='left');ttk.Entry(a,textvariable=self.reason,width=35).pack(side='left')
        ttk.Button(a,text='Previsualizar',command=lambda:ui.attempt(self.preview)).pack(side='left')
        self.save_button=ttk.Button(a,text='Guardar revision',state='disabled',command=lambda:ui.attempt(self.save));self.save_button.pack(side='left')
        self.output=ui.text_panel(self.window,readonly=True)
        for v in (*self.vars.values(),self.expected,self.reason):v.trace_add('write',self.invalidate)
        self.refresh()
        self.baseline=self.snapshot()
    def snapshot(self):
        return canonical(dict(fields={k:v.get() for k,v in self.vars.items()},
            events=self.events,revision=self.expected.get(),reason=self.reason.get()))
    def dirty(self):
        return self.snapshot()!=self.baseline
    def confirm_discard(self):
        return not self.dirty() or messagebox.askyesno('Cambios pendientes','Descartar el borrador de fills no guardado?',parent=self.window)
    def close(self):
        if self.confirm_discard():self.window.destroy()
    def invalidate(self,*args):
        self.preview_token=None;self.save_button.configure(state='disabled')
        self.status.set('Borrador pendiente de previsualizar. Sin ejecucion.')
        self.ui.put(self.output,'')
    def refresh(self):
        rows=self.ui.store.list_records()
        self.parents={f"{r['input']['day']} | {r['input']['session']} | r{r['revision']}":r for r in rows}
        self.parent_box.configure(values=list(self.parents))
        ids=[]
        if self.ui.companion_path.is_file():
            with self.ui.companion() as j:ids=[r['input']['trade_id'] for r in j.inventory()['partial_latest']]
        self.existing_box.configure(values=ids)
    def new_draft(self):
        if not self.confirm_discard():return
        self.loaded_identity=None
        for v in self.vars.values():v.set('')
        for v in self.ev.values():v.set('')
        self.expected.set('0');self.reason.set('');self.parent_choice.set('');self.existing.set('')
        self.events=[];self.redraw();self.baseline=self.snapshot()
    def select_parent(self):
        r=self.parents.get(self.parent_choice.get())
        if r is None:raise ValueError('Seleccione padre explicito')
        for k,v in dict(day=r['input']['day'],session=r['input']['session'],parent_revision=r['revision'],parent_row_hash=r['row_hash']).items():self.vars[k].set(str(v))
    def load_existing(self):
        tid=self.existing.get()
        if not tid or not self.ui.companion_path.is_file():raise ValueError('Seleccione operacion')
        with self.ui.companion() as j:rows=j.history(tid)
        if not rows:raise ValueError('Operacion desconocida')
        if not self.confirm_discard():return
        r=rows[-1];self.loaded_identity=(r['input']['trade_id'],r['input']['order_id'])
        for k,v in flatten(r['input']).items():self.vars[k].set(v)
        self.events=r['input']['events'];self.expected.set(str(r['revision']));self.reason.set('');self.redraw();self.baseline=self.snapshot()
    def redraw(self):
        self.tree.delete(*self.tree.get_children())
        for i,e in enumerate(self.events):
            f=e['fill'];self.tree.insert('', 'end',iid=str(i),values=(e['kind'],f['at'],f['price'],f['contracts'],f['commission_usd']))
        self.invalidate()
    def selected(self):
        s=self.tree.selection()
        if not s:raise ValueError('Seleccione fill')
        return int(s[0])
    def edit_selected(self,_=None):
        if not self.tree.selection():return
        e=self.events[self.selected()]
        for k,v in dict(e['fill'],fill_id=e['fill_id'],kind=e['kind']).items():self.ev[k].set(str(v))
    def new_event(self):return event_from_fields({k:v.get() for k,v in self.ev.items()})
    def add(self):self.events.append(self.new_event());self.redraw()
    def replace(self):self.events[self.selected()]=self.new_event();self.redraw()
    def remove(self):self.events.pop(self.selected());self.redraw()
    def packet(self):
        r=record_from_fields({k:v.get() for k,v in self.vars.items()},self.events)
        raw,review=verified(r);n=integer(self.expected.get());reason=self.reason.get().strip() or None
        if self.loaded_identity is not None and self.loaded_identity!=(raw['trade_id'],raw['order_id']):raise ValueError('Identidad de revision fija; use Nuevo borrador')
        return r,raw,review,n,reason
    def preview(self):
        self.invalidate()
        r,raw,review,n,reason=self.packet()
        history=self.ui.store.history(day=r['day'],session=r['session'])
        rev=raw['parent_revision']
        if rev>len(history) or history[rev-1]['row_hash']!=raw['parent_row_hash']:raise ValueError('Padre no coincide')
        if history[rev-1]['review']['reported_status']=='no_trade_reported':raise ValueError('Padre declara no trade')
        if datetime.fromisoformat(history[rev-1]['input']['as_of'])>r['as_of']:raise ValueError('Corte padre posterior')
        if self.ui.companion_path.is_file():
            with self.ui.companion() as j:old=j.history(raw['trade_id'])
        else:old=[]
        if n!=len(old):raise ValueError('Revision desactualizada; recargue operacion')
        if old and old[-1]['input']!=raw and not reason:raise ValueError('Motivo revision requerido')
        self.preview_token=digest(dict(raw=raw,revision=n,reason=reason))
        self.ui.put(self.output,pretty(review));self.save_button.configure(state='normal')
        self.status.set('Previsualizacion valida. Guardado revalida padre, identidad y revision.')
        return review
    def save(self):
        r,raw,review,n,reason=self.packet()
        if self.preview_token!=digest(dict(raw=raw,revision=n,reason=reason)):raise ValueError('Previsualice el borrador actual')
        self.invalidate()
        with self.ui.companion() as j:row=j.save(record=r,expected_revision=n,revision_reason=reason)
        self.loaded_identity=(raw['trade_id'],raw['order_id']);self.expected.set(str(row['revision']));self.reason.set('');self.baseline=self.snapshot()
        self.ui.refresh_partial();self.ui.partial_choice.set(raw['trade_id']);self.ui.show_history()
        self.refresh();self.status.set('Revision guardada. Sin ejecucion.')
        return row

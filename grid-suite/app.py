"""Run python app.py. Eight tools, one desktop shell."""
import tkinter as tk
from tkinter import ttk, filedialog, simpledialog, messagebox
import json, queue, threading
from pathlib import Path
import core as c

BG='#111214'; PANEL='#1d1e20'; INK='#f3f2ef'; DIM='#a5a5a5'; RED='#ef453e'
TOOLS=['HUB','TERMINAL','STACK','WATCH','MEMORY','LAB','GUARD','CONTAINER']
class App:
    def __init__(self,root):
        self.root=root; root.title('GRID / SUITE 1.0'); root.geometry('1050x720'); root.minsize(780,550); root.configure(bg=BG)
        style=ttk.Style(); style.theme_use('clam'); style.configure('.',background=PANEL,foreground=INK,fieldbackground=PANEL,font=('Segoe UI',10)); style.configure('TButton',padding=8); style.configure('TEntry',padding=5)
        head=tk.Frame(root,bg=BG); head.pack(fill='x',padx=24,pady=18); tk.Label(head,text='●  GRID / SUITE',bg=BG,fg=INK,font=('Segoe UI',25,'bold')).pack(anchor='w'); tk.Label(head,text='LOCAL / PRIVATE / INTELLIGENT',bg=BG,fg=RED,font=('Consolas',10)).pack(anchor='w')
        nav=tk.Frame(root,bg=BG); nav.pack(fill='x',padx=18)
        for n in TOOLS: ttk.Button(nav,text=n,command=lambda n=n:self.page(n)).pack(side='left',padx=3)
        self.body=tk.Frame(root,bg=BG); self.body.pack(fill='both',expand=True,padx=24,pady=12)
        self.status=tk.StringVar(value='READY'); tk.Label(root,textvariable=self.status,bg=BG,fg=DIM,anchor='w').pack(fill='x',padx=24,pady=(0,12))
        self.busy=False; self.watching=False; self.watch_id=None; self.output=None; self.page('HUB')
    def field(self,label,default=''):
        row=tk.Frame(self.form,bg=BG); row.pack(fill='x',pady=3); tk.Label(row,text=label,width=19,anchor='w',bg=BG,fg=DIM).pack(side='left')
        e=ttk.Entry(row); e.insert(0,default); e.pack(side='left',fill='x',expand=True); return e
    def buttons(self,*items):
        row=tk.Frame(self.form,bg=BG); row.pack(fill='x',pady=6)
        for label,fn in items: ttk.Button(row,text=label,command=lambda f=fn:self.safe(f)).pack(side='left',padx=(0,5))
    def safe(self,fn):
        try: fn()
        except Exception as e: self.status.set(str(e)); messagebox.showerror('GRID',str(e))
    def show(self,text):
        self.output.configure(state='normal'); self.output.delete('1.0','end'); self.output.insert('1.0',str(text)); self.output.configure(state='disabled')
    def work(self,fn,done=None):
        if self.busy: raise ValueError('Another action is running.')
        self.busy=True; self.status.set('WORKING'); q=queue.Queue()
        def worker():
            try:q.put((True,fn()))
            except Exception as e:q.put((False,str(e)))
        def poll():
            try:ok,value=q.get_nowait()
            except queue.Empty:self.root.after(100,poll); return
            self.busy=False; self.status.set('READY' if ok else 'ERROR')
            if ok and done: self.safe(lambda:done(value))
            else:self.show(value)
        threading.Thread(target=worker,daemon=True).start(); poll()
    def folder(self,entry):
        p=filedialog.askdirectory()
        if p:entry.delete(0,'end');entry.insert(0,p)
    def page(self,name):
        if self.busy: self.status.set('Wait for current action to finish'); return
        self.stop_watch()
        for w in self.body.winfo_children(): w.destroy()
        self.form=tk.Frame(self.body,bg=BG); self.form.pack(fill='x')
        tk.Label(self.form,text='GRID / '+name,bg=BG,fg=INK,font=('Segoe UI',18,'bold')).pack(anchor='w',pady=5)
        getattr(self,'setup_'+name.lower())()
        frame=tk.Frame(self.body,bg=BG);frame.pack(fill='both',expand=True)
        self.output=tk.Text(frame,bg=PANEL,fg=INK,insertbackground=INK,font=('Consolas',10),wrap='word',relief='flat',padx=10,pady=10)
        scroll=ttk.Scrollbar(frame,command=self.output.yview);scroll.pack(side='right',fill='y');self.output.configure(yscrollcommand=scroll.set);self.output.pack(fill='both',expand=True)
        self.show('Ready. Choose an action above.')
    def setup_hub(self):
        self.buttons(*[(n,lambda n=n:self.page(n)) for n in TOOLS[1:5]])
        self.buttons(*[(n,lambda n=n:self.page(n)) for n in TOOLS[5:]])
        self.buttons(*[(n,lambda n=n:self.open_external(n)) for n in ('DOT','GIT','AI','TRACK')],('Configured apps',lambda:self.show(json.dumps(c.launchers(),indent=2))))
        self.buttons(('Configure external app',self.configure_external))
    def configure_external(self):
        n=simpledialog.askstring('External app','DOT, GIT, AI or TRACK')
        if not n:return
        n=n.upper().strip()
        if n not in ('DOT','GIT','AI','TRACK'):raise ValueError('Unknown app')
        p=filedialog.askopenfilename(filetypes=[('Python','*.py')])
        if p:c.set_launcher(n,p);self.show('Saved '+n)
    def open_external(self,n):
        p=c.launchers().get(n)
        if not p:raise ValueError('Configure the downloaded app first.')
        if messagebox.askyesno('Launch trusted code',f'Run {p} using this Python interpreter?'):c.launch(p);self.show('Launched '+n)
    def setup_terminal(self):
        self.cwd=self.field('Working directory',str(Path.home())); self.question=self.field('Describe task','show git status')
        self.buttons(('Choose folder',lambda:self.folder(self.cwd)),('Suggest command',self.suggest),('Run suggested',self.run_suggested))
        self.preset=ttk.Combobox(self.form,values=list(c.PRESETS),state='readonly');self.preset.current(0);self.preset.pack(fill='x')
        self.buttons(('Run selected preset',self.run_preset));self.pending=None
    def suggest(self):
        key,args=c.suggest(self.question.get());self.pending=args
        self.show(f'{key}\n{args}\nNo command has run.' if args else 'No matching preset. Choose one manually.')
    def run_suggested(self):
        if not self.pending:raise ValueError('Generate a suggestion first.')
        self.run_args(self.pending)
    def run_preset(self):self.run_args(c.PRESETS[self.preset.get()])
    def run_args(self,args):
        cwd=self.cwd.get()
        if messagebox.askyesno('Execute trusted command',f'{args}\nWorking folder: {cwd}\nTests execute repository code. Only use trusted projects.'):self.work(lambda:c.command(args,cwd))
    def setup_stack(self):
        self.package=self.field('Package (optional)')
        self.buttons(('Inspect dependencies',self.inspect_dependencies),('Check conflicts',lambda:self.work(lambda:c.command([c.sys.executable,'-m','pip','check']))))
    def inspect_dependencies(self):
        query=self.package.get().strip(); self.work(lambda:c.stack_report(c.dependency_graph(),query))
    def setup_watch(self):
        self.url=self.field('Service URL','http://localhost:8000/');self.interval=self.field('Interval seconds','30')
        self.buttons(('Check now',self.check_now),('Start monitoring',self.start_watch),('Stop',self.stop_watch),('Recent checks',lambda:self.show('\n'.join(map(str,c.check_history())))))
    def check_now(self):
        url=self.url.get().strip();self.work(lambda:c.record_check(url),lambda r:self.show(f'{url}\nHTTP {r[0] or "unreachable"}\n{r[1]} ms'))
    def start_watch(self):
        if self.busy: raise ValueError('Wait for current action.')
        sec=int(self.interval.get())
        if not 10<=sec<=3600:raise ValueError('Use 10–3600 seconds.')
        self.stop_watch();self.watching=True
        def tick():
            if not self.watching:return
            if not self.busy:self.safe(self.check_now)
            self.watch_id=self.root.after(sec*1000,tick)
        tick()
    def stop_watch(self):
        self.watching=False
        if self.watch_id is not None:self.root.after_cancel(self.watch_id);self.watch_id=None
    def setup_memory(self):
        self.folder_entry=self.field('Selected folder');self.query=self.field('Question / search');self.model=self.field('Local Ollama model')
        self.buttons(('Choose folder',lambda:self.folder(self.folder_entry)),('Search sources',lambda:self.search_memory(False)),('Ask local model',lambda:self.search_memory(True)))
    def search_memory(self,ai):
        folder,query,model=self.folder_entry.get(),self.query.get(),self.model.get()
        if ai and not messagebox.askyesno('Local model','Send retrieved excerpts to Ollama on localhost? Use a genuinely local model and a folder without secrets.'):return
        def run():
            result=c.retrieve(c.documents(folder),query)
            ctx='\n\n'.join(f'{p}:{line} [score {score}]\n{text}' for p,line,text,score in result)
            if not ctx:return 'No matching passages.'
            return (c.answer_local(query,ctx,model)+'\n\nSOURCES\n'+ctx) if ai else ctx
        self.work(run)
    def setup_lab(self):
        self.exp=[self.field(n,d) for n,d in [('Run name','Experiment 1'),('Model','RandomForest'),('Dataset',''),('Parameters JSON','{}'),('Metrics JSON','{"accuracy":0.9}'),('Compare metric','accuracy')]]
        self.low=tk.BooleanVar(value=False);ttk.Checkbutton(self.form,text='Lower metric is better',variable=self.low).pack(anchor='w')
        self.buttons(('Save experiment',self.save_exp),('List runs',lambda:self.show('\n'.join(map(str,c.experiments())))),('Compare runs',lambda:self.show('\n'.join(map(str,c.compare(c.experiments(),self.exp[5].get(),self.low.get()))))),('Export JSON',self.export_runs))
    def save_exp(self):
        ident=c.add_experiment(*(e.get() for e in self.exp[:5]));self.show(f'Saved experiment {ident}. Metrics are user supplied.')
    def export_runs(self):
        p=filedialog.asksaveasfilename(defaultextension='.json')
        if p:Path(p).write_text(json.dumps(c.experiments(),indent=2),encoding='utf-8');self.show('Exported.')
    def setup_guard(self):
        self.guard_folder=self.field('Repository folder')
        self.buttons(('Choose folder',lambda:self.folder(self.guard_folder)),('Scan source',self.scan_guard),('Dependency check',lambda:self.work(lambda:c.command([c.sys.executable,'-m','pip','check']))))
    def scan_guard(self):
        root=self.guard_folder.get()
        self.work(lambda:'\n'.join(f'{p}:{n} — {label}' for p,n,label in c.scan(c.documents(root))) or 'No rule matches. This is not proof of safety.')
    def setup_container(self):
        self.container=self.field('Container name / ID')
        self.buttons(*[(n.title(),lambda n=n:self.docker(n)) for n in ('containers','images','networks','stats')])
        self.buttons(*[(n.title(),lambda n=n:self.docker(n)) for n in ('inspect','logs','start','stop')])
    def docker(self,n):
        target=self.container.get().strip()
        if n in ('start','stop') and not messagebox.askyesno('Confirm Docker action',f'{n.upper()} {target}? This changes the running service.'):return
        self.work(lambda:c.docker(n,target))

if __name__=='__main__':
    root=tk.Tk();App(root);root.mainloop()

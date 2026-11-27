"""Tk desktop GUI for tclrootN."""
import json
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
import tclroot as core

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('tclrootN 0.1.0 — NXTPAPER research')
        self.geometry('820x640')
        self.minsize(650,460)
        top=ttk.Frame(self,padding=16); top.pack(fill='x')
        ttk.Label(top,text='tclrootN',font=('TkDefaultFont',22,'bold')).pack(anchor='w')
        ttk.Label(top,text='Experimental · 9469X / 9469X1 / 9469X2 · no automatic flashing').pack(anchor='w')
        ttk.Label(top,text='Root/unlock is NOT verified on NXTPAPER 11 Plus. Back up before any external flash.').pack(anchor='w',pady=(6,0))
        buttons=ttk.Frame(self,padding=(16,0)); buttons.pack(fill='x')
        self.buttons=[]
        for i,(label,fn) in enumerate([('ADB diagnostics',lambda:self.work(core.probe,'adb')),('Fastboot diagnostics',lambda:self.work(core.probe,'fastboot')),('Inventory firmware',self.inventory),('Inspect image / SHA-256',self.inspect),('Scan PLLK log',self.log),('ECID converter',self.ecid),('Patch local image copy',self.patch),('Save report',self.save)]):
            b=ttk.Button(buttons,text=label,command=fn); b.grid(row=i//2,column=i%2,sticky='ew',padx=4,pady=4); self.buttons.append(b)
        buttons.columnconfigure(0,weight=1); buttons.columnconfigure(1,weight=1)
        frame=ttk.Frame(self,padding=16); frame.pack(fill='both',expand=True)
        self.output=tk.Text(frame,wrap='word',font=('TkFixedFont',10)); self.output.pack(side='left',fill='both',expand=True)
        scroll=ttk.Scrollbar(frame,command=self.output.yview); scroll.pack(side='right',fill='y'); self.output.configure(yscrollcommand=scroll.set)
        self.show('Connect an authorized tablet via USB or choose a local firmware file. See README.md for evidence and risks.')
    def show(self,result):
        self.output.insert('end', (result if isinstance(result,str) else json.dumps(result,indent=2))+'\n\n'); self.output.see('end')
    def work(self,fn,*args):
        for b in self.buttons:b.configure(state='disabled')
        def task():
            try: result=fn(*args)
            except Exception as e: result=f'Error: {e}'
            self.after(0,lambda:self.done(result))
        threading.Thread(target=task,daemon=True).start()
    def done(self,result):
        self.show(result)
        for b in self.buttons:b.configure(state='normal')
    def inventory(self):
        folder=filedialog.askdirectory()
        if folder:self.work(core.firmware_inventory,folder)
    def inspect(self):
        path=filedialog.askopenfilename()
        if path:
            pattern=simpledialog.askstring('Optional hex pattern','Search hex bytes (blank for hash only):',initialvalue='')
            if pattern is not None:self.work(core.inspect_image,path,pattern)
    def log(self):
        path=filedialog.askopenfilename()
        if path:self.work(core.scan_log,path)
    def ecid(self):
        value=simpledialog.askstring('ECID','Eight-digit decimal ECID:')
        if value is not None:self.work(core.ecid_hex,value)
    def patch(self):
        if not messagebox.askyesno('Experimental','This creates a local modified file only. A wrong firmware patch can brick a device if flashed. Proceed only with your own verified original?'):return
        source=filedialog.askopenfilename(title='Original image')
        if not source:return
        args=[]
        for label in ['Expected SHA-256 of original','Verified byte offset (0x...)','Expected original hex bytes','Replacement hex bytes']:
            val=simpledialog.askstring('Local patch',label)
            if val is None:return
            args.append(val)
        try: offset=int(args[1],0)
        except ValueError:messagebox.showerror('Invalid offset','Use decimal or 0x-prefixed hex');return
        dst=filedialog.asksaveasfilename(title='New output file',defaultextension='.img')
        if dst:self.work(core.patch_image,source,dst,offset,args[2],args[3],args[0])
    def save(self):
        path=filedialog.asksaveasfilename(defaultextension='.txt')
        if path:
            try:
                with open(path,'w',encoding='utf-8') as f:f.write(self.output.get('1.0','end-1c'))
            except OSError as e:messagebox.showerror('Save error',str(e))
if __name__=='__main__':App().mainloop()

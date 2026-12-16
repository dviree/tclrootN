"""Tk desktop GUI for tclrootN."""
import json
import os
import sys
from pathlib import Path
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
import tclroot as core
import windows_tools
import mtk_tools
import usb_tools
import subprocess
import time
from child_process import child_env

REBOOT_HELP = "TCL NXTPAPER 11 Plus (9469X1/X2) — restart and connection help\n\nNormal restart: hold Power + Volume Up while Android is running, then select Restart.\nForced shutdown: if frozen, hold Power alone for at least 8 seconds until the tablet switches off. Release it, then hold Power again to restart.\nFor MTKClient/Antumbra diagnostics: identify via ADB first. Once no operation is running, unplug USB and power off completely (Power + Volume Up > Power off). Start the diagnostic on the PC, then connect USB without pressing any tablet buttons. MT6789 uses preloader mode according to MTKClient documentation; exact 9469X compatibility is unverified.\nA charging icon alone does not prove that the USB data connection failed. Check USB status and the timestamped connection history: a briefly visible MediaTek port means Windows detected a device; a Windows device problem suggests checking drivers. Antumbra needs the MediaTek VCOM driver; UsbDk is for MTKClient, not Antumbra. Try a known data cable and a direct USB port if no matching device appears.\nIf connection fails, cancel the diagnostic before disconnecting or restarting. Never reboot or unplug during a partition write. Do not select Wipe data/Factory reset in Recovery.\nSources: TCL 9469X user manual (Power/Lock key, troubleshooting); upstream MTKClient README."

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('tclrootN 0.4.3 — NXTPAPER 11 Plus')
        self.geometry('940x800')
        self.adb_identity = None
        self.antumbra_result = None
        self.antumbra_backup_result = None
        self.antumbra_exe = None
        self.mtk_probe_result = None
        self.mtk_backup_result = None
        self.mtk_cancel = threading.Event()
        self.usb_stop = threading.Event()
        self.assets = Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parent))/'assets'/'9469X1_X2'
        self.minsize(650,460)
        top=ttk.Frame(self,padding=16); top.pack(fill='x')
        ttk.Label(top,text='tclrootN',font=('TkDefaultFont',22,'bold')).pack(anchor='w')
        ttk.Label(top,text='9469X1 / 9469X2 · Windows companion for ADB, firmware and Magisk').pack(anchor='w')
        ttk.Label(top,text='Antumbra unlock experimental for 9469X; verify device and backups first.').pack(anchor='w',pady=(6,0))
        self.usb_status=tk.StringVar(value='USB: initializing')
        ttk.Label(top,textvariable=self.usb_status,wraplength=860).pack(anchor='w',pady=(4,0))
        buttons=ttk.Frame(self,padding=(16,0)); buttons.pack(fill='x')
        self.buttons=[]
        for i,(label,fn) in enumerate([('Restart / connection help',self.reboot_help),('Check Windows tools',self.setup_tools),('Install UsbDk (offline)',self.install_driver),('Open MTKClient GUI',self.open_mtk_gui),('Open MTKClient CLI',self.open_mtk_cli),('1. Identify tablet (ADB)',self.identify),('2. Antumbra diagnostic (Windows)',self.antumbra_probe),('3. Back up seccfg (Windows)',self.antumbra_backup),('4. Unlock seccfg (Windows)',self.antumbra_unlock),('5. Verify fastboot unlock',lambda:self.work(core.verify_unlock,self.adb_identity)),('MTKClient diagnostic',self.mtk_probe),('MTKClient back up seccfg',self.mtk_backup),('MTKClient unlock (experimental)',self.mtk_unlock),('Inventory firmware',self.inventory),('Inspect image / SHA-256',self.inspect),('Scan PLLK log',self.log),('ECID converter',self.ecid),('Patch local image copy',self.patch),('6. Flash patched Magisk image',self.flash),('Save report',self.save)]):
            b=ttk.Button(buttons,text=label,command=fn); b.grid(row=i//2,column=i%2,sticky='ew',padx=4,pady=4); self.buttons.append(b)
        buttons.columnconfigure(0,weight=1); buttons.columnconfigure(1,weight=1)
        self.cancel_button=ttk.Button(buttons,text='Cancel diagnostic',command=self.mtk_cancel.set,state='disabled')
        self.cancel_button.grid(row=(len(self.buttons)+1)//2,column=0,columnspan=2,sticky='ew',padx=4,pady=4)
        frame=ttk.Frame(self,padding=16); frame.pack(fill='both',expand=True)
        self.output=tk.Text(frame,wrap='word',font=('TkFixedFont',10)); self.output.pack(side='left',fill='both',expand=True)
        scroll=ttk.Scrollbar(frame,command=self.output.yview); scroll.pack(side='right',fill='y'); self.output.configure(yscrollcommand=scroll.set)
        self.show('Connect an authorized tablet via USB or choose a local firmware file. See README.md for evidence and risks.')
        self.show(REBOOT_HELP)
        if sys.platform == 'win32':
            threading.Thread(target=self.monitor_usb,daemon=True).start()
            self.protocol('WM_DELETE_WINDOW',self.close_app)
        if sys.platform == 'win32' and getattr(sys, 'frozen', False):
            self.show('Preparing embedded Windows tools offline...')
            self.work(windows_tools.setup)
    def reboot_help(self):
        messagebox.showinfo('TCL NXTPAPER restart and connection help',REBOOT_HELP)
    def close_app(self):
        if any(str(b.cget('state'))=='disabled' for b in self.buttons):
            messagebox.showwarning('Operation running','Finish the active operation before closing. Diagnostics can be cancelled.')
            return
        self.usb_stop.set()
        self.destroy()
    def monitor_usb(self):
        previous=None
        last_seen=None
        native=True
        while not self.usb_stop.is_set():
            try:
                if native:
                    try:
                        rows=usb_tools.fast_usb_snapshot()
                    except OSError:
                        native=False
                        rows=usb_tools.usb_snapshot()
                else:
                    rows=usb_tools.usb_snapshot()
                devices='; '.join(r['name']+' ['+r['id']+'] '+r['status'] for r in rows)
                driver=usb_tools.driver_status()
                current=(driver,devices)
                if current!=previous:
                    stamp=time.strftime('%H:%M:%S')
                    if devices:
                        last_seen=stamp+' '+devices
                    text='USB: '+driver+' | '+(devices or 'No matching device currently detected')
                    if not devices and last_seen:
                        text+=' | Last seen: '+last_seen
                    if not native:
                        text+=' | Slower PnP fallback'
                    self.after(0,lambda value=text,when=stamp:self.update_usb(value,when))
                    previous=current
            except (RuntimeError,tk.TclError):
                if self.usb_stop.is_set(): return
                text='USB monitor unavailable'
                if text!=previous:
                    try:self.after(0,lambda value=text:self.update_usb(value,time.strftime('%H:%M:%S')))
                    except (RuntimeError,tk.TclError):return
                    previous=text
            except Exception as e:
                text='USB monitor: '+str(e)
                if text!=previous:
                    try:self.after(0,lambda value=text:self.update_usb(value,time.strftime('%H:%M:%S')))
                    except (RuntimeError,tk.TclError):return
                    previous=text
            self.usb_stop.wait(0.20 if native else 2)
    def update_usb(self,value,stamp):
        self.usb_status.set(value)
        self.show('['+stamp+'] '+value)
    def install_driver(self):
        if sys.platform!='win32':return
        if messagebox.askyesno('Install UsbDk','Install official UsbDk 1.0.22 x64 from the embedded verified MSI? Windows will ask for administrator approval. Disconnect your tablet first.'):
            self.work(usb_tools.install_usbdk)
    def _launch_mtk(self, gui):
        folder=windows_tools.tools_dir()/'mtkclient'
        exe=folder/('mtk_gui.exe' if gui else 'mtkclient.exe')
        if not exe.is_file():
            messagebox.showerror('MTKClient','Embedded MTKClient executable missing. Run "Check Windows tools" first.');return
        self.adb_identity=None
        self.antumbra_result=self.antumbra_backup_result=None
        self.mtk_probe_result=self.mtk_backup_result=None
        try:
            if gui:
                log_path=folder/'mtk-gui.log'
                with log_path.open('w',encoding='utf-8') as log:
                    p=subprocess.Popen([str(exe)],cwd=str(folder),env=child_env(),
                        stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,
                        creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                self.show('MTKClient GUI log: '+str(log_path))
                def wait_gui():
                    rc=p.wait()
                    if rc:
                        try:self.after(0,lambda:self.show(f'MTKClient GUI exited with code {rc}. Check {log_path}'))
                        except (RuntimeError,tk.TclError):pass
                threading.Thread(target=wait_gui,daemon=True).start()
            else:
                cmd=str(Path(os.environ.get('SystemRoot',r'C:\Windows'))/'System32'/'cmd.exe')
                subprocess.Popen([cmd,'/d','/k','"'+str(exe)+'" --help'],cwd=str(folder),env=child_env(),
                                 creationflags=getattr(subprocess,'CREATE_NEW_CONSOLE',0))
        except OSError as e:
            messagebox.showerror('MTKClient','Could not launch MTKClient: '+str(e));return
        self.show({'launched':exe.name,'note':'Opened in a separate window; tclrootN stays usable. Identify the tablet again here before any guided operation.'})
    def open_mtk_gui(self):
        if sys.platform=='win32' and messagebox.askyesno('Upstream MTKClient GUI','This is the original advanced MTKClient tool, outside the guided tclrootN safety checks. Use only your own tablet and do not write without verified backups. Continue?'):
            self._launch_mtk(True)
    def open_mtk_cli(self):
        if sys.platform=='win32' and messagebox.askyesno('Upstream MTKClient CLI','Advanced standalone CLI; guided safety checks do not apply. Continue?'):
            self._launch_mtk(False)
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
        self.cancel_button.configure(state='disabled')
        self.show(result)
        for b in self.buttons:b.configure(state='normal')
    def setup_tools(self):
        if sys.platform != 'win32':
            messagebox.showerror('Windows only', 'Use your operating system package manager.'); return
        if windows_tools.bundled_dir().is_dir() or getattr(sys, 'frozen', False):
            self.work(windows_tools.setup); return
        if messagebox.askyesno('Download official tools', 'Download Android Platform-Tools from Google and Antumbra v1.1.0 from GitHub? By continuing you accept the Android SDK terms (https://developer.android.com/tools/releases/platform-tools). USB drivers are separate.'):
            self.work(windows_tools.setup)
    def identify(self):
        self.work(self._identify)
    def _identify(self):
        identity=core.probe('adb')
        self.adb_identity=identity if identity['target_model'] else None
        self.antumbra_result=None
        self.antumbra_backup_result=None
        self.mtk_probe_result=None
        self.mtk_backup_result=None
        return identity
    def _antumbra_inputs(self):
        if sys.platform!='win32':
            messagebox.showerror('Windows only','Antumbra v1.1.0 in this workflow requires Windows.');return None
        if not self.adb_identity:
            messagebox.showerror('Identify tablet','Identify the 9469X tablet through ADB first.');return None
        if not self.antumbra_exe:
            self.antumbra_exe=windows_tools.antumbra_exe()
        if not self.antumbra_exe:
            self.antumbra_exe=filedialog.askopenfilename(title='Select official Antumbra v1.1.0 antumbra.exe',filetypes=[('Windows executable','*.exe')])
        if not self.antumbra_exe:return None
        da=self.assets/'decrypted_JRD_Bellona11.5VisionWifi_5006_V1.bin'
        auth=self.assets/'decrypted_JRD_6577.auth'
        return (self.antumbra_exe,str(da),str(auth))
    def antumbra_probe(self):
        args=self._antumbra_inputs()
        if args:
            self.antumbra_result=None
            self.antumbra_backup_result=None
            self.mtk_cancel.clear()
            self.cancel_button.configure(state='normal')
            self.work(self._antumbra_probe,*args)
    def _antumbra_probe(self,*args):
        result=core.antumbra_diagnostic(*args,self.adb_identity,self.mtk_output,self.mtk_cancel)
        self.antumbra_result=result if result['compatible_probe'] else None
        self.antumbra_backup_result=None
        return result
    def antumbra_backup(self):
        args=self._antumbra_inputs()
        if not args:return
        if not self.antumbra_result:
            messagebox.showerror('Diagnostics','Run Antumbra diagnostic successfully first.');return
        path=filedialog.asksaveasfilename(title='New seccfg backup (keep this file)',defaultextension='.bin',initialfile='seccfg-9469X-backup.bin')
        if path:
            self.antumbra_backup_result=None
            self.work(self._antumbra_backup,*args,path)
    def _antumbra_backup(self,*args):
        result=core.antumbra_backup(*args[:3],self.adb_identity,self.antumbra_result,args[3],self.mtk_output)
        self.antumbra_backup_result=result
        return result
    def antumbra_unlock(self):
        args=self._antumbra_inputs()
        if not args:return
        if not self.antumbra_result:
            messagebox.showerror('Diagnostics','Run Antumbra diagnostic successfully first.');return
        if not self.antumbra_backup_result:
            messagebox.showerror('Backup','Back up seccfg successfully first.');return
        if not messagebox.askyesno('Experimental unlock',
            'This writes the seccfg partition. It has NOT been proven to unlock the 9469X. '
            'It may erase data or prevent boot. Confirm you have a backup and the connected device is the same 9469X you identified. Continue?'):
            return
        phrase=simpledialog.askstring('Final confirmation','Type UNLOCK 9469X exactly:')
        if phrase is None:return
        diagnostic=self.antumbra_result
        backup=self.antumbra_backup_result
        self.antumbra_result=None
        self.antumbra_backup_result=None
        self.work(core.antumbra_unlock,*args,self.adb_identity,diagnostic,backup,phrase,self.mtk_output)
    def mtk_inputs(self):
        if sys.platform != 'win32' or not self.adb_identity:
            messagebox.showerror('MTKClient','Windows and ADB identification of the 9469X are required.')
            return None
        return (str(self.assets/'decrypted_JRD_Bellona11.5VisionWifi_5006_V1.bin'),
                str(self.assets/'decrypted_JRD_6577.auth'), self.adb_identity)
    def mtk_output(self, line):
        self.after(0, lambda: self.show(line.rstrip()))
    def mtk_probe(self):
        args=self.mtk_inputs()
        if not args:return
        self.mtk_probe_result=None
        self.mtk_backup_result=None
        self.mtk_cancel.clear()
        self.cancel_button.configure(state='normal')
        self.work(self._mtk_probe,*args)
    def _mtk_probe(self,*args):
        result=mtk_tools.diagnostic(*args,self.mtk_output,self.mtk_cancel)
        self.mtk_probe_result=result if result['compatible_probe'] else None
        return result
    def mtk_backup(self):
        args=self.mtk_inputs()
        if not args:return
        if not self.mtk_probe_result:
            messagebox.showerror('MTKClient','Run successful MTKClient diagnostic first.')
            return
        path=filedialog.asksaveasfilename(defaultextension='.bin',initialfile='mtkclient-seccfg-backup.bin')
        if not path:return
        self.mtk_backup_result=None
        self.work(self._mtk_backup,*args,self.mtk_probe_result,path)
    def _mtk_backup(self,*args):
        result=mtk_tools.backup(*args,self.mtk_output)
        self.mtk_backup_result=result
        return result
    def mtk_unlock(self):
        args=self.mtk_inputs()
        if not args:return
        if not self.mtk_probe_result or not self.mtk_backup_result:
            messagebox.showerror('MTKClient','Successful MTKClient diagnostic and backup required.')
            return
        if not messagebox.askyesno('Experimental unlock','This writes seccfg, may wipe data or brick the tablet. Confirm that this is the same identified tablet and you have recovery firmware and backups. MTKClient has not been verified on 9469X. Continue?'):
            return
        phrase=simpledialog.askstring('Final confirmation','Type UNLOCK 9469X exactly:')
        if phrase!='UNLOCK 9469X':return
        probe,saved=self.mtk_probe_result,self.mtk_backup_result
        self.mtk_probe_result=self.mtk_backup_result=None
        self.work(mtk_tools.unlock,*args,probe,saved,phrase,self.mtk_output)
    def flash(self):
        if not self.adb_identity:
            messagebox.showerror('Identify tablet','Connect the tablet and run ADB diagnostics first.');return
        path=filedialog.askopenfilename(title='Magisk patched image from this exact firmware',filetypes=[('Image','*.img'),('All files','*')])
        if not path:return
        partition=simpledialog.askstring('Partition','Type boot or init_boot after checking the exact stock image patched in Magisk:')
        if partition is None:return
        partition=partition.strip()
        if partition not in ('boot','init_boot'):
            messagebox.showerror('Partition','Only boot and init_boot are supported.');return
        if not messagebox.askyesno('Confirm device and backup',
            'This writes a partition on the connected tablet. Confirm the image was patched by Magisk from the exact current firmware, that you have a stock image for recovery, and that personal data is backed up. Continue?'):
            return
        phrase=simpledialog.askstring('Final confirmation',f'Type FLASH {partition.upper()} exactly:')
        if phrase is None:return
        self.work(core.magisk_flash,path,partition,self.adb_identity,phrase)
    def inventory(self):
        folder=filedialog.askdirectory();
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
if __name__=='__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--offline-self-test':
        from offline_test import self_test
        sys.exit(self_test(sys.argv[2]))
    else:
        App().mainloop()

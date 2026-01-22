from __future__ import annotations

import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from installer_gen.config.io import load_config, save_config
from installer_gen.core.builder import build_project


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Installer Generator")
        self.geometry("820x520")
        try:
            self.state("zoomed")
        except Exception:
            pass
        self.resizable(False, False)

        self.update_idletasks()
        w = self.winfo_width()
        h = self.winfo_height()
        self.minsize(w, h)
        self.maxsize(w, h)

        self.config_path = tk.StringVar(value="installer.yml")
        self.backend = tk.StringVar(value="nsis")
        self.out_dir = tk.StringVar(value="artifacts")
        self.compile_var = tk.BooleanVar(value=True)

        self.name = tk.StringVar(value="ExampleApp")
        self.version = tk.StringVar(value="1.0.0")
        self.publisher = tk.StringVar(value="Example Corp")
        self.install_dir = tk.StringVar(value="$PROGRAMFILES\\ExampleApp")
        self.output_name = tk.StringVar(value="ExampleApp_Setup")
        self.icon_file = tk.StringVar(value="")

        self.files = []
        self.shortcuts = []

        self._build_ui()

    def _build_ui(self):
        pad = {"padx": 8, "pady": 6}

        top = ttk.Frame(self)
        top.pack(fill="x", **pad)

        ttk.Label(top, text="Config:").pack(side="left")
        ttk.Entry(top, textvariable=self.config_path, width=40).pack(side="left", padx=6)
        ttk.Button(top, text="Open", command=self.open_cfg).pack(side="left")
        ttk.Button(top, text="Save", command=self.save_cfg).pack(side="left", padx=6)

        main = ttk.Frame(self)
        main.pack(fill="both", expand=True, **pad)

        left = ttk.LabelFrame(main, text="App")
        left.pack(side="left", fill="both", expand=True, padx=6, pady=6)

        def row(label, var):
            r = ttk.Frame(left)
            r.pack(fill="x", padx=8, pady=4)
            ttk.Label(r, text=label, width=14).pack(side="left")
            ttk.Entry(r, textvariable=var).pack(side="left", fill="x", expand=True)

        row("Name", self.name)
        row("Version", self.version)
        row("Publisher", self.publisher)
        row("Install dir", self.install_dir)
        row("Output name", self.output_name)

        r_icon = ttk.Frame(left)
        r_icon.pack(fill="x", padx=8, pady=4)
        ttk.Label(r_icon, text="Icon", width=14).pack(side="left")
        ttk.Entry(r_icon, textvariable=self.icon_file).pack(side="left", fill="x", expand=True)
        ttk.Button(r_icon, text="Browse", command=self.browse_icon).pack(side="left", padx=6)

        right = ttk.Frame(main)
        right.pack(side="right", fill="both", expand=True, padx=6, pady=6)

        lf_files = ttk.LabelFrame(right, text="Files (sources copied to staging)")
        lf_files.pack(fill="both", expand=True, padx=6, pady=6)

        self.files_list = tk.Listbox(lf_files, height=8)
        self.files_list.pack(fill="both", expand=True, padx=8, pady=6)

        btns_f = ttk.Frame(lf_files)
        btns_f.pack(fill="x", padx=8, pady=6)
        ttk.Button(btns_f, text="Add Folder/File", command=self.add_file).pack(side="left")
        ttk.Button(btns_f, text="Remove", command=self.remove_file).pack(side="left", padx=6)

        lf_sc = ttk.LabelFrame(right, text="Shortcuts (Start Menu group)")
        lf_sc.pack(fill="both", expand=True, padx=6, pady=6)

        self.sc_list = tk.Listbox(lf_sc, height=6)
        self.sc_list.pack(fill="both", expand=True, padx=8, pady=6)

        btns_s = ttk.Frame(lf_sc)
        btns_s.pack(fill="x", padx=8, pady=6)
        ttk.Button(btns_s, text="Add Shortcut", command=self.add_shortcut).pack(side="left")
        ttk.Button(btns_s, text="Remove", command=self.remove_shortcut).pack(side="left", padx=6)

        bottom = ttk.LabelFrame(self, text="Build")
        bottom.pack(fill="x", **pad)

        r1 = ttk.Frame(bottom)
        r1.pack(fill="x", padx=8, pady=6)

        ttk.Label(r1, text="Backend:").pack(side="left")
        ttk.Radiobutton(r1, text="NSIS", variable=self.backend, value="nsis").pack(side="left", padx=6)
        ttk.Radiobutton(r1, text="Inno", variable=self.backend, value="inno").pack(side="left", padx=6)

        ttk.Label(r1, text="Out dir:").pack(side="left", padx=12)
        ttk.Entry(r1, textvariable=self.out_dir, width=24).pack(side="left")
        ttk.Checkbutton(r1, text="Compile .exe (if compiler installed)", variable=self.compile_var).pack(side="left", padx=12)

        r2 = ttk.Frame(bottom)
        r2.pack(fill="x", padx=8, pady=6)
        ttk.Button(r2, text="Build", command=self.build).pack(side="left")
        ttk.Button(r2, text="Generate config into file", command=self.save_cfg).pack(side="left", padx=8)

        self.log = tk.Text(self, height=6)
        self.log.pack(fill="both", padx=14, pady=8, expand=False)
        self._log("Ready. Use Open/Save, then Build.")

    def _log(self, msg: str):
        self.log.insert("end", msg + "\n")
        self.log.see("end")

    def browse_icon(self):
        p = filedialog.askopenfilename(title="Select icon", filetypes=[("Icon", "*.ico"), ("All", "*.*")])
        if p:
            self.icon_file.set(p)

    def add_file(self):
        p = filedialog.askopenfilename(title="Select file (Cancel to pick folder)")
        if p:
            self.files.append({"source": p, "target": "$INSTDIR"})
            self.files_list.insert("end", p)
            return
        d = filedialog.askdirectory(title="Select folder")
        if d:
            self.files.append({"source": d, "target": "$INSTDIR"})
            self.files_list.insert("end", d)

    def remove_file(self):
        sel = list(self.files_list.curselection())
        for i in reversed(sel):
            self.files_list.delete(i)
            self.files.pop(i)

    def add_shortcut(self):
        win = tk.Toplevel(self)
        win.title("Add Shortcut")
        win.geometry("420x140")

        name = tk.StringVar(value="My App")
        target = tk.StringVar(value="app.exe")

        frm = ttk.Frame(win)
        frm.pack(fill="both", expand=True, padx=10, pady=10)
        ttk.Label(frm, text="Name").grid(row=0, column=0, sticky="w")
        ttk.Entry(frm, textvariable=name).grid(row=0, column=1, sticky="ew", padx=6)
        ttk.Label(frm, text="Target (relative)").grid(row=1, column=0, sticky="w")
        ttk.Entry(frm, textvariable=target).grid(row=1, column=1, sticky="ew", padx=6)
        frm.columnconfigure(1, weight=1)

        def ok():
            n = name.get().strip()
            t = target.get().strip()
            if not n or not t:
                messagebox.showerror("Error", "Name and target are required")
                return
            self.shortcuts.append({"name": n, "target": t})
            self.sc_list.insert("end", f"{n} -> {t}")
            win.destroy()

        ttk.Button(frm, text="Add", command=ok).grid(row=2, column=1, sticky="e", pady=10)

    def remove_shortcut(self):
        sel = list(self.sc_list.curselection())
        for i in reversed(sel):
            self.sc_list.delete(i)
            self.shortcuts.pop(i)

    def open_cfg(self):
        p = filedialog.askopenfilename(title="Open config", filetypes=[("YAML", "*.yml *.yaml"), ("JSON", "*.json"), ("All", "*.*")])
        if not p:
            return
        self.config_path.set(p)
        try:
            data = load_config(p)
            app = data.get("app", {})
            self.name.set(app.get("name", ""))
            self.version.set(app.get("version", ""))
            self.publisher.set(app.get("publisher", ""))
            self.install_dir.set(app.get("install_dir", ""))
            self.output_name.set(app.get("output_name", ""))
            self.icon_file.set(data.get("icon_file", "") or "")

            self.files = data.get("files", []) or []
            self.shortcuts = data.get("shortcuts", []) or []

            self.files_list.delete(0, "end")
            for f in self.files:
                self.files_list.insert("end", f.get("source", ""))

            self.sc_list.delete(0, "end")
            for s in self.shortcuts:
                self.sc_list.insert("end", f'{s.get("name","")} -> {s.get("target","")}')

            self._log(f"Loaded config: {p}")
        except Exception as e:
            messagebox.showerror("Open failed", str(e))

    def save_cfg(self):
        path = self.config_path.get().strip() or "installer.yml"
        data = {
            "app": {
                "name": self.name.get().strip(),
                "version": self.version.get().strip(),
                "publisher": self.publisher.get().strip(),
                "install_dir": self.install_dir.get().strip(),
                "output_name": self.output_name.get().strip(),
            },
            "icon_file": (self.icon_file.get().strip() or None),
            "files": self.files,
            "shortcuts": self.shortcuts,
        }
        try:
            save_config(path, data)
            self._log(f"Saved config: {path}")
        except Exception as e:
            messagebox.showerror("Save failed", str(e))

    def build(self):
        # Ensure config is saved
        self.save_cfg()
        try:
            res = build_project(
                config_path=self.config_path.get().strip() or "installer.yml",
                backend=self.backend.get(),
                out_dir=self.out_dir.get().strip() or "artifacts",
                do_compile=bool(self.compile_var.get()),
            )
            self._log(f"Generated script: {res.script_path}")
            self._log(f"Staging dir: {res.staging_dir}")
            if res.exe_path:
                self._log(f"EXE: {res.exe_path}")
            else:
                self._log("EXE not created (compiler not found or compilation disabled).")
            messagebox.showinfo("Build", "Build finished. Check artifacts folder.")
        except Exception as e:
            messagebox.showerror("Build failed", str(e))


def run_gui():
    app = App()
    app.mainloop()

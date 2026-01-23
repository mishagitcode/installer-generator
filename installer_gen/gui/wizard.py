from __future__ import annotations

import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from installer_gen.config.io import load_config, save_config
from installer_gen.core.builder import build_project


class Wizard(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Installer Generator Wizard")

        self.resizable(False, False)

        self.config_path = tk.StringVar(value="")
        self.build_dir = tk.StringVar(value="build")
        self.backend = tk.StringVar(value="nsis")
        self.do_compile = tk.BooleanVar(value=True)

        self.app_name = tk.StringVar(value="ExampleApp")
        self.app_version = tk.StringVar(value="1.0.0")
        self.app_publisher = tk.StringVar(value="Example Publisher")
        self.install_dir = tk.StringVar(value="$PROGRAMFILES\\ExampleApp")
        self.output_name = tk.StringVar(value="ExampleApp_Setup")
        self.files: list[str] = []

        self._container = ttk.Frame(self)
        self._container.pack(fill="both", expand=True, padx=16, pady=16)

        self.step1 = Step1(self._container, self)
        self.step2 = Step2(self._container, self)

        self.step1.grid(row=0, column=0, sticky="nsew")
        self.step2.grid(row=0, column=0, sticky="nsew")

        self.show_step(1)

        self.after(0, lambda: self._resize_to_frame(self.step1))

    def show_step(self, n: int):
        if n == 1:
            self.step1.tkraise()
            self.after(0, lambda: self._resize_to_frame(self.step1))
        else:
            self.step2.tkraise()
            self.after(0, lambda: self._resize_to_frame(self.step2))

    def _resize_to_frame(self, frame: ttk.Frame):
        self.update_idletasks()

        w = frame.winfo_reqwidth() + 48
        h = frame.winfo_reqheight() + 48

        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        w = min(w, sw - 80)
        h = min(h, sh - 80)

        self.geometry(f"{w}x{h}")
        self.resizable(False, False)

    def build_config_from_manual(self) -> dict:
        if not self.files:
            raise ValueError("Add at least one file/folder to include into payload.")
        return {
            "app": {
                "name": self.app_name.get().strip(),
                "version": self.app_version.get().strip(),
                "publisher": self.app_publisher.get().strip(),
                "install_dir": self.install_dir.get().strip(),
                "output_name": self.output_name.get().strip(),
            },
            "files": [{"source": p, "target": "$INSTDIR"} for p in self.files],
            "shortcuts": {"start_menu": True, "desktop": True},
            "license_file": "LICENSE.txt",
        }


class Step1(ttk.Frame):
    def __init__(self, parent, app: Wizard):
        super().__init__(parent)
        self.app = app

        ttk.Label(
            self,
            text="Step 1: Select existing YAML config OR fill fields manually",
            font=("Segoe UI", 16, "bold"),
        ).pack(anchor="w", pady=(0, 12))

        box = ttk.LabelFrame(self, text="Option A: Use existing config (YAML)")
        box.pack(fill="x", pady=8)

        row = ttk.Frame(box)
        row.pack(fill="x", padx=10, pady=10)
        ttk.Entry(row, textvariable=app.config_path, width=80).pack(side="left", padx=(0, 8))
        ttk.Button(row, text="Browse YAML", command=self.browse_yaml).pack(side="left")

        box2 = ttk.LabelFrame(self, text="Option B: Manual config")
        box2.pack(fill="x", pady=8)

        def field(label, var):
            r = ttk.Frame(box2)
            r.pack(fill="x", padx=10, pady=4)
            ttk.Label(r, text=label, width=16).pack(side="left")
            ttk.Entry(r, textvariable=var).pack(side="left", fill="x", expand=True)

        field("App name", app.app_name)
        field("Version", app.app_version)
        field("Publisher", app.app_publisher)
        field("Install dir", app.install_dir)
        field("Output name", app.output_name)

        files_box = ttk.Frame(box2)
        files_box.pack(fill="both", padx=10, pady=10)
        self.listbox = tk.Listbox(files_box, height=8)
        self.listbox.pack(side="left", fill="both", expand=True)
        btns = ttk.Frame(files_box)
        btns.pack(side="left", padx=10, fill="y")
        ttk.Button(btns, text="Add File", command=self.add_file).pack(fill="x", pady=4)
        ttk.Button(btns, text="Add Folder", command=self.add_folder).pack(fill="x", pady=4)
        ttk.Button(btns, text="Remove", command=self.remove).pack(fill="x", pady=4)

        ttk.Button(self, text="Continue →", command=self.continue_to_step2).pack(anchor="e", pady=16)

    def browse_yaml(self):
        p = filedialog.askopenfilename(filetypes=[("YAML", "*.yml *.yaml"), ("All", "*.*")])
        if p:
            self.app.config_path.set(p)

    def add_file(self):
        p = filedialog.askopenfilename()
        if p:
            self.app.files.append(p)
            self.listbox.insert("end", p)

    def add_folder(self):
        d = filedialog.askdirectory()
        if d:
            self.app.files.append(d)
            self.listbox.insert("end", d)

    def remove(self):
        sel = list(self.listbox.curselection())
        for i in reversed(sel):
            self.listbox.delete(i)
            self.app.files.pop(i)

    def continue_to_step2(self):
        # Validate that either yaml chosen OR manual has files
        if self.app.config_path.get().strip():
            try:
                load_config(self.app.config_path.get().strip())
            except Exception as e:
                messagebox.showerror("Invalid config", str(e))
                return
        else:
            try:
                _ = self.app.build_config_from_manual()
            except Exception as e:
                messagebox.showerror("Manual config error", str(e))
                return

        self.app.show_step(2)


class Step2(ttk.Frame):
    def __init__(self, parent, app: Wizard):
        super().__init__(parent)
        self.app = app

        ttk.Label(
            self,
            text="Step 2: Choose backend & build directory, then Build",
            font=("Segoe UI", 16, "bold"),
        ).pack(anchor="w", pady=(0, 12))

        row = ttk.Frame(self)
        row.pack(fill="x", pady=10)

        ttk.Label(row, text="Backend:").pack(side="left")
        ttk.Radiobutton(row, text="NSIS", variable=app.backend, value="nsis").pack(side="left", padx=10)
        ttk.Radiobutton(row, text="Inno", variable=app.backend, value="inno").pack(side="left", padx=10)

        row2 = ttk.Frame(self)
        row2.pack(fill="x", pady=10)
        ttk.Label(row2, text="Build dir:").pack(side="left")
        ttk.Entry(row2, textvariable=app.build_dir, width=60).pack(side="left", padx=10)
        ttk.Button(row2, text="Browse", command=self.browse_build_dir).pack(side="left")

        ttk.Checkbutton(self, text="Compile .exe (requires makensis/iscc)", variable=app.do_compile).pack(
            anchor="w", pady=8
        )

        btnrow = ttk.Frame(self)
        btnrow.pack(fill="x", pady=16)
        ttk.Button(btnrow, text="← Back", command=lambda: app.show_step(1)).pack(side="left")
        ttk.Button(btnrow, text="Build", command=self.build).pack(side="right")

        self.log = tk.Text(self, height=14)
        self.log.pack(fill="both", expand=True, pady=10)

    def browse_build_dir(self):
        d = filedialog.askdirectory()
        if d:
            self.app.build_dir.set(d)

    def _log(self, s: str):
        self.log.insert("end", s + "\n")
        self.log.see("end")

    def build(self):
        try:
            cfg_path = self.app.config_path.get().strip()
            if cfg_path:
                use_cfg = cfg_path
            else:
                # save temp config into build dir
                build_dir = self.app.build_dir.get().strip() or "build"
                temp_cfg = f"{build_dir}/installer.yml"
                data = self.app.build_config_from_manual()
                save_config(temp_cfg, data)
                use_cfg = temp_cfg

            res = build_project(
                config_path=use_cfg,
                backend=self.app.backend.get(),
                build_dir=self.app.build_dir.get().strip() or "build",
                do_compile=bool(self.app.do_compile.get()),
            )

            self._log(f"Spec: {res.spec_path}")
            self._log(f"Payload: {res.payload_dir}")
            if res.exe_path:
                self._log(f"EXE created: {res.exe_path}")
                messagebox.showinfo("Build", "Installer EXE created successfully.")
            else:
                self._log("EXE not created (compiler not found or compile disabled).")
                messagebox.showwarning("Build", "Spec generated, but EXE not created.")
        except Exception as e:
            messagebox.showerror("Build failed", str(e))


def run_wizard():
    Wizard().mainloop()

# Installer Generator (DSL-based)

---

**Table of Contents**
1. [Project Description](#-project-description)
2. [Project Structure](#-project-structure)
3. [How to Launch the Project](#-how-to-launch-the-project)
   - [Installation](#1-installation)
   - [Launch via CLI](#2-launch-via-cli)
   - [Launch via GUI](#3-launch-via-gui)
4. [Technologies](#-technologies)

---

## 📝 Project Description

**Installer Generator** — a Python project for generating software installers based on declarative configuration (DSL in YAML format).

The project allows you to:
- describe installer parameters in a simple YAML file;
- automatically generate installer scripts;
- build `.exe` installers for Windows;
- work both via **CLI** and via **graphical wizard (GUI)**.

Currently, two backends are supported:
- **NSIS**
- **Inno Setup**

The project was implemented using design patterns (Builder, Bridge, Factory, Interpreter) and can be easily extended with new installer backends.

---

## 📂 Project Structure

```text
installer-generator/
├── installer_gen/
│   ├── backends/
│   │   ├── nsis.py              # Implementation of the NSIS backend
│   │   ├── inno.py              # Implementation of the Inno Setup backend
│   │   └── _common.py           # Common utilities (run_cmd, which, env)
│   │
│   ├── config/
│   │   ├── models.py            # Pydantic configuration models
│   │   └── io.py                # Loading/saving YAML
│   │
│   ├── core/
│   │   ├── builder.py           # The core logic of the installer assembly
│   │   └── validator.py         # Configuration validation
│   │
│   ├── gui/
│   │   └── wizard.py            # 2-step GUI wizard (Tkinter)
│   │
│   ├── patterns/
│   │   ├── backend_bridge.py    # Bridge pattern for backends
│   │   ├── build_builder.py     # Builder + Director
│   │   └── interpreter.py       # Interpreter for routes
│   │
│   ├── templates/
│   │   ├── nsis.nsi.j2          # Jinja2-template NSIS
│   │   └── inno.iss.j2          # Jinja2-template Inno Setup
│   │
│   ├── db/
│   │   ├── models.py            # SQLAlchemy-models
│   │   └── session.py           # Session in DB
│   │
│   └── cli.py                   # CLI-interface
│
├── build/                        # Assembly catalogue (generated)
│   ├── installer_specs/          # .nsi / .iss files
│   ├── payload/                  # Files for installation
│   ├── output/                   # Ready .exe
│   └── logs/                     # Compilation logs
│
├── requirements.txt
└── README.md
```

---

## 🚀 How to launch the project

### 1. Installation

1) Clone the repository and navigate to the project directory:
```bash
git clone https://github.com/mishagitcode/installer-generator
```
```bash
cd installer-generator
```

2) Create and activate a virtual environment:
```bash
python -m venv venv
```
```bash
venv\Scripts\activate
```

3) Establish dependencies:
```bash
pip install -r requirements.txt
```

4) Install external tools:
- NSIS — for nsis backend (makensis required)
- Inno Setup 6 — for inno backend (ISCC.exe required)

Ensure that compilers are available in PATH:
```bash
where makensis
```
```bash
where iscc
```

### 2. Launch via CLI

The CLI interface allows you to generate an installation script and (optionally) compile an `.exe` file based on a YAML configuration.

#### Example of launch:
```bash
python -m installer_gen build --config installer.yml --backend inno --out build
```

#### Parameters:

- --config — path to the installer configuration YAML file
- --backend — installer type:
    - nsis — NSIS
    - inno — Inno Setup
- --out — directory for build results (default is build)

#### Result:

- build/installer_specs/ — generated script (.nsi or .iss)
- build/payload/ — files that will be included in the installer
- build/output/ — generated .exe installer (if compilation is enabled)
- build/logs/ — compilation logs (if available)

### 3. Launch via GUI

To start the graphical interface, perform the following steps:
```bash
python -m installer_gen gui
```

#### The GUI operates in a step-by-step interface format and consists of two stages:

#### **Step 1 — Configuration**
- selecting an existing YAML file or
- manually entering application parameters:
  - name
  - version
  - publisher
  - installation directory
  - name of the source installer
  - adding files or folders to the payload

#### **Step 2 — Collection**

- selection of the installer backend (NSIS / Inno)
- selection of the build directory
- enabling/disabling .exe compilation
- starting the Build process

#### During assembly:
- the process log is displayed in the GUI window;
- after completion, a message about success or error is displayed;
- the window automatically adjusts to the content.

---

## 🛠 Technologies
- Python 3.10+
- Tkinter — graphical interface
- Jinja2 — installer templating
- PyYAML — DSL configuration
- SQLAlchemy — build history storage
- NSIS — installer generation
- Inno Setup — installer generation

---

Developed by [mishagitcode](https://github.com/mishagitcode)

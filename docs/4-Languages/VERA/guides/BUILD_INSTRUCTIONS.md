# Omnisystem Build Instructions

**All build scripts are located in**: `scripts/build/`  
**All executables are built to**: `launchers/`

---

## Quick Start

### Build Everything

```powershell
# Navigate to build directory
cd scripts/build

# Run master build script
.\Build-All.ps1
```

Or directly from anywhere:

```powershell
PowerShell -ExecutionPolicy Bypass -File "scripts/build/Build-All.ps1"
```

### Build GUI Only

```powershell
cd scripts/build
.\Build-Omnisystem-GUI.ps1 -Launch
```

### Build TUI Only

```powershell
cd scripts/build
.\Build-Omnisystem-TUI.ps1
```

---

## Run the Executables

After building, executables are in: `launchers/`

```powershell
# GUI launcher
.\launchers\Omnisystem.exe

# TUI launcher
.\launchers\Omnisystem_TUI.exe

# Or use the batch launcher
PowerShell -ExecutionPolicy Bypass -File "scripts/build/Omnisystem-Launch.bat"
```

---

## Directory Structure

```

├── scripts/
│   └── build/                  ← ALL BUILD SCRIPTS HERE
│       ├── Build-All.ps1       (Master orchestrator)
│       ├── Build-Omnisystem-GUI.ps1
│       ├── Build-Omnisystem-TUI.ps1
│       ├── Omnisystem-Launch.bat
│       └── README.md           (Complete build documentation)
│
└── launchers/                  ← ALL EXECUTABLES HERE
    ├── Omnisystem.exe          (Built executable)
    ├── Omnisystem_TUI.exe      (Built executable)
    └── README.md               (Launcher documentation)
```

---

## Complete Documentation

For detailed build instructions, see:
- `scripts/build/README.md` - Complete build system documentation
- `launchers/README.md` - Executable documentation

---

**Status**: Production Ready  
**Version**: 29.0.0


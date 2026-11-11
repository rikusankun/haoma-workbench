"""Record a regression snapshot of the windowed exe on this machine.

A truly clean Windows image (no Python, no VC++ redistributable) is not available
here. The snapshot records the bootloader subsystem, size, and imported DLLs so
the next machine can compare them. Subsystem 2 means the file does not open a
console. python3xx.dll is not a bootloader import; the onefile archive carries it.
"""
import json
import os
import struct
from pathlib import Path

root = Path(__file__).resolve().parents[1]
exe = root / 'dist' / '号码工作台.exe'
data = exe.read_bytes()
pe_offset = struct.unpack_from('<I', data, 0x3C)[0]
subsystem = struct.unpack_from('<H', data, pe_offset + 24 + 68)[0]
imports = []
try:
    import pefile
    pe = pefile.PE(str(exe))
    for entry in getattr(pe, 'DIRECTORY_ENTRY_IMPORT', []) or []:
        imports.append(entry.dll.decode('ascii', 'replace'))
except ImportError:
    imports.append('pefile-not-installed')

snapshot = {
    'exe': str(exe),
    'size_bytes': exe.stat().st_size,
    'pe_subsystem': subsystem,
    'pe_subsystem_name': {2: 'WINDOWS_GUI', 3: 'WINDOWS_CUI'}.get(subsystem, 'other'),
    'bootloader_imports': imports,
    'python_not_required_on_target': not any(name.lower().startswith('python') for name in imports),
    'log_dir': os.path.join(os.environ.get('LOCALAPPDATA', ''), 'NumberWorkbench', 'logs'),
    'clean_machine_without_python_or_vc_redist': 'not run on this host',
}
destination = root / 'artifacts' / 'gui-baseline.json'
destination.parent.mkdir(parents=True, exist_ok=True)
destination.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(snapshot, ensure_ascii=False, indent=2))

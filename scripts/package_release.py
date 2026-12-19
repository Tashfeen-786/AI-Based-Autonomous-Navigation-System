"""Build and sanity-check the requested complete source ZIP."""
from __future__ import annotations
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
import sys
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT.parent/'Mohammad_Tashfeen_AI_Autonomous_Navigation_System.zip'
REQUIRED=['LICENSE','README.md','START_APPLICATION.bat','requirements.txt','.env.example','.gitignore','src/server.py','src/navigation/planner.py','src/navigation/control.py','src/navigation/perception.py','frontend/index.html','frontend/styles.css','frontend/app.js','tests/test_planner.py','tests/test_control.py','tests/test_api.py','docs/ARCHITECTURE.md','docs/TEST_REPORT.md','docs/TROUBLESHOOTING.md','docs/DEPLOYMENT.md','docs/DEVELOPMENT_LOG.md','docs/ENVIRONMENT_ASSESSMENT.md','docs/GITHUB_PROOF_PLAN.md','requirements-vision.txt','requirements-dev.txt','presentation/AI_Autonomous_Navigation_System.pptx','scripts/capture_screenshots.py','scripts/build_presentation.py','scripts/package_release.py']
SCREENSHOTS=[f'screenshots/{name}' for name in ['01_Homepage.png','02_Login.png','03_Signup.png','04_Guest_Access.png','05_Dashboard.png','06_Simulation_Environment.png','07_Start_Goal_Selection.png','08_Obstacle_Placement.png','09_AStar_Path_Planning.png','10_Robot_Navigation.png','11_Obstacle_Avoidance.png','12_Navigation_Results.png','13_Analytics.png','14_Computer_Vision.png','15_Profile.png','16_Account_Settings.png']]
EXCLUDED_DIRS={'.venv','venv','__pycache__','.pytest_cache','.mypy_cache','.ruff_cache','node_modules','.git','.cache','build','dist','target'}

def allowed(path: Path) -> bool:
    rel=path.relative_to(ROOT)
    if any(part in EXCLUDED_DIRS for part in rel.parts):return False
    if path.name == '.env' or (path.name.startswith('.env.') and path.name != '.env.example') or path.suffix in {'.pyc','.pyo'}:return False
    if path.name.startswith('navigation.') and path.suffix=='.db':return False
    if path.suffix=='.db' or path.name.endswith(('.db-wal','.db-shm')):return False
    return path.is_file()

def main():
    entries=sorted(p for p in ROOT.rglob('*') if allowed(p))
    if OUT.exists():OUT.unlink()
    with ZipFile(OUT,'w',compression=ZIP_DEFLATED,compresslevel=8) as z:
        for p in entries:z.write(p,(ROOT.name+'/'+p.relative_to(ROOT).as_posix()))
    with ZipFile(OUT,'r') as z:
        bad=z.testzip();names=set(z.namelist());prefix=ROOT.name+'/'
        if bad:raise RuntimeError(f'Corrupt ZIP entry: {bad}')
        missing=[prefix+p for p in REQUIRED+SCREENSHOTS if prefix+p not in names]
        if missing:raise RuntimeError('Missing required files: '+', '.join(missing))
        prohibited=[n for n in names if any(f'/{d}/' in n for d in EXCLUDED_DIRS) or n.endswith('.db') or n.endswith(('.pyc','.pyo')) or n.endswith('/.env')]
        if prohibited:raise RuntimeError('Prohibited files in archive: '+', '.join(prohibited))
        zero=[n for n in names if n.startswith(prefix) and not n.endswith('/') and z.getinfo(n).file_size==0 and not n.endswith(('.gitkeep',))]
        if zero:raise RuntimeError('Unexpected empty deliverables: '+', '.join(zero))
        ppt=prefix+'presentation/AI_Autonomous_Navigation_System.pptx'
        from io import BytesIO
        import zipfile
        with ZipFile(BytesIO(z.read(ppt))) as deck:
            if deck.testzip():raise RuntimeError('PowerPoint OOXML package has a corrupt member.')
            if 'ppt/presentation.xml' not in deck.namelist():raise RuntimeError('PowerPoint presentation manifest is missing.')
        screenshots=[n for n in names if n.startswith(prefix+'screenshots/') and n.endswith('.png')]
        if len(screenshots)!=16:raise RuntimeError(f'Expected 16 screenshots; found {len(screenshots)}')
        for n in screenshots:
            data=z.read(n)
            if not data.startswith(b'\x89PNG\r\n\x1a\n'):raise RuntimeError(f'Invalid PNG signature: {n}')
        print(f'PASS: {OUT} ({OUT.stat().st_size:,} bytes)')
        print(f'PASS: ZIP CRC integrity; {len(names)} entries; {len(screenshots)} screenshots; valid embedded .pptx package.')
        print('PASS: Required startup, source, tests, documentation, dependency files, screenshots and presentation are present.')
        print('PASS: .venv, caches, .env secrets and SQLite files are excluded.')
if __name__=='__main__':main()

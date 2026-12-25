from contextlib import redirect_stdout
from io import StringIO
import subprocess
import sys
from src.build import main, ROOT

log=StringIO()
with redirect_stdout(log):
    main()
print(log.getvalue())
(ROOT/'reports/profile.txt').write_text(log.getvalue(),encoding='utf8')
for args in [['-m','unittest','discover','-s','tests','-v'],['src/notebook.py']]:
    subprocess.run([sys.executable,*args],cwd=ROOT,check=True)

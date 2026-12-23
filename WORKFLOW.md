# WORKFLOW - Crime and Punishment

1. **Etapa 0 (1o turno):** Read PASSAGEM.md, CONTEXTO.md, patchnotes.md, git status -s and git log -n 5 --oneline via 1-line PowerShell with Write-Progress and Set-Clipboard -Path "C:\Users\tiago\AppData\Local\Temp\inspecao.txt"..n2. **Comandos curtos:** Always 1 line (<= 1.000 chars), UTF-8 without BOM, 	ry/catch redirected to $env:TEMP\inspecao.txt.
3. **Arquitetura:** Keep modules in src/ small (<= 120 lines), UI strings in i18n/*.json, validate with py -m py_compile src\*.py.
4. **Encerramento:** Update PASSAGEM.md (replace), CONTEXTO.md (if needed) and patchnotes.md (newest patch on top) before commit/push.

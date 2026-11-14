# Gera o executável. Uso: clique com o botão direito > "Executar com o PowerShell"
# ou, no terminal do PyCharm: .\compilar.ps1
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

# Lê a versão do versao.py (única fonte da verdade)
$linha = Select-String -Path "versao.py" -Pattern 'VERSAO\s*=\s*"([^"]+)"'
if (-not $linha) { throw "Nao achei VERSAO em versao.py" }
$versao = $linha.Matches[0].Groups[1].Value
$arquivo = "$versao.0"   # Windows exige 4 numeros: 1.0.0 -> 1.0.0.0
Write-Host "Compilando versao $versao ..."

# Usa o flet do .venv do projeto
$flet = Join-Path $PSScriptRoot ".venv\Scripts\flet.exe"
if (-not (Test-Path $flet)) { throw "flet nao encontrado em .venv\Scripts. Crie/ative o .venv e instale as dependencias." }

# Limpa builds anteriores
foreach ($p in "build", "dist", "Assistente-IA-Suporte-Tecnico.spec") {
    if (Test-Path $p) { Remove-Item $p -Recurse -Force }
}

& $flet pack iniciar.py `
    --name "Assistente-IA-Suporte-Tecnico" `
    --icon "icone.ico" `
    --product-name "Assistente de IA no Suporte Técnico" `
    --product-version $versao `
    --file-version $arquivo `
    --file-description "Assistente de IA no Suporte Técnico" `
    --company-name "Alexandre Bueno Nunes" `
    --copyright "© 2026 Alexandre Bueno Nunes" `
    --onedir `
    "--pyinstaller-build-args=--paths=backend;frontend"

if ($LASTEXITCODE -ne 0) { throw "A build falhou (codigo $LASTEXITCODE)." }

Write-Host ""
Write-Host "Pronto: dist\Assistente-IA-Suporte-Tecnico  (versao $versao)"
Write-Host "Lembrete: copie dados\, banco_faiss\ e .env para dentro da pasta antes de zipar."
Write-Host "Depois: git tag v$versao  e crie a Release com o mesmo titulo."

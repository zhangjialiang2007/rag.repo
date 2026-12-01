param(
    [Parameter(Position = 0)]
    [ValidateSet('menu', 'start', 'restart-frontend', 'restart-backend', 'stop')]
    [string]$Action = 'menu'
)

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$BackendDir = Join-Path $Root 'backend'
$FrontendDir = Join-Path $Root 'frontend'
$VenvPython = Join-Path $BackendDir '.venv\Scripts\python.exe'
$BackendPort = 8000
$FrontendPort = 5173

function Write-Step {
    param([string]$Message)
    Write-Host "[RAG] $Message" -ForegroundColor Cyan
}

function Ensure-Dependencies {
    if (-not (Test-Path $VenvPython)) {
        Write-Step '首次运行：创建 Python 虚拟环境并安装后端依赖…'
        python -m venv (Join-Path $BackendDir '.venv')
        & $VenvPython -m pip install --upgrade pip setuptools --quiet
        & $VenvPython -m pip install -e $BackendDir --quiet
        if ($LASTEXITCODE -ne 0) { throw '后端依赖安装失败' }
    }
    if (-not (Test-Path (Join-Path $FrontendDir 'node_modules'))) {
        Write-Step '首次运行：安装前端依赖…'
        Push-Location $FrontendDir
        npm install --no-audit --no-fund
        Pop-Location
        if ($LASTEXITCODE -ne 0) { throw '前端依赖安装失败' }
    }
}

function Stop-PortProcess {
    param([int]$Port)
    $connections = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    if (-not $connections) {
        Write-Step "端口 $Port 当前无监听进程"
        return
    }
    $processIds = $connections.OwningProcess | Sort-Object -Unique
    foreach ($processId in $processIds) {
        Stop-Process -Id $processId -Force -ErrorAction SilentlyContinue
        Write-Step "已停止端口 $Port 进程 PID=$processId"
    }
    Start-Sleep -Milliseconds 800
}

function Start-Backend {
    Ensure-Dependencies
    $env:PYTHONPATH = $BackendDir
    $env:HF_ENDPOINT = 'https://hf-mirror.com'
    Write-Step "启动后端服务 http://127.0.0.1:$BackendPort"
    Start-Process -FilePath $VenvPython -ArgumentList @(
        '-m', 'uvicorn', 'app.main:app', '--reload',
        '--host', '127.0.0.1', '--port', "$BackendPort"
    ) -WorkingDirectory $BackendDir
}

function Start-Frontend {
    Ensure-Dependencies
    $npm = (Get-Command npm.cmd -ErrorAction SilentlyContinue).Source
    if (-not $npm) { throw '未找到 npm，请先安装 Node.js' }
    Write-Step "启动前端服务 http://localhost:$FrontendPort"
    Start-Process -FilePath $npm -ArgumentList @('run', 'dev') -WorkingDirectory $FrontendDir
}

switch ($Action) {
    'start' {
        Stop-PortProcess $BackendPort
        Stop-PortProcess $FrontendPort
        Start-Backend
        Start-Frontend
        Write-Step '前后端已启动，稍后访问 http://localhost:5173'
    }
    'restart-frontend' {
        Stop-PortProcess $FrontendPort
        Start-Frontend
        Write-Step '前端已重启'
    }
    'restart-backend' {
        Stop-PortProcess $BackendPort
        Start-Backend
        Write-Step '后端已重启'
    }
    'stop' {
        Stop-PortProcess $BackendPort
        Stop-PortProcess $FrontendPort
        Write-Step '前后端已停止'
    }
    'menu' {
        while ($true) {
            Write-Host ''
            Write-Host '========== RAG 项目管理 ==========' -ForegroundColor Green
            Write-Host ' 1. 一键启动前后端'
            Write-Host ' 2. 重启前端'
            Write-Host ' 3. 重启后端'
            Write-Host ' 4. 停止全部'
            Write-Host ' 0. 退出'
            Write-Host '==================================='
            $choice = Read-Host '请选择操作'
            switch ($choice) {
                '1' { & $MyInvocation.MyCommand.Path -Action start }
                '2' { & $MyInvocation.MyCommand.Path -Action restart-frontend }
                '3' { & $MyInvocation.MyCommand.Path -Action restart-backend }
                '4' { & $MyInvocation.MyCommand.Path -Action stop }
                '0' { return }
                default { Write-Step '无效选择，请重新输入' }
            }
            if ($choice -ne '0') {
                Read-Host '按回车返回菜单' | Out-Null
            }
        }
    }
}

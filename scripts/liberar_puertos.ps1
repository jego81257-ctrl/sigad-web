# Libera puertos SIGAD (8000 backend, 5173 frontend) si quedaron ocupados
param([int[]]$Ports = @(8000, 5173))

foreach ($port in $Ports) {
    $conns = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    foreach ($c in $conns) {
        $procId = $c.OwningProcess
        if (-not $procId) { continue }
        try {
            $proc = Get-Process -Id $procId -ErrorAction Stop
            Write-Host "[*] Puerto $port ocupado por $($proc.ProcessName) (PID $procId) - cerrando..."
            Stop-Process -Id $procId -Force -ErrorAction Stop
            Start-Sleep -Milliseconds 500
        } catch {
            Write-Host "[AVISO] No se pudo cerrar PID $procId en puerto $port"
        }
    }
}

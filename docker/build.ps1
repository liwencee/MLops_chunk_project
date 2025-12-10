# docker/build.ps1
# PowerShell helper to build the Docker image from the repository root
try {
    $scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
    $repoRoot = Resolve-Path (Join-Path $scriptDir "..")
    Push-Location $repoRoot

    Write-Host "Checking for Docker..."
    $dockerPath = Get-Command docker -ErrorAction SilentlyContinue
    if (-not $dockerPath) {
        Write-Error "Docker is not installed or not available on PATH. Install Docker Desktop or ensure 'docker' is on PATH."
        exit 2
    }

    # Basic check that Docker daemon responds
    try {
        docker version --format '{{.Server.Version}}' | Out-Null
    } catch {
        Write-Error "Docker daemon is not responding. Ensure Docker Desktop (or dockerd) is running."
        exit 3
    }

    Write-Host "Building Docker image from project root: $repoRoot"
    docker build -f docker/Dockerfile -t churn-inference:latest .
} finally {
    Pop-Location
}

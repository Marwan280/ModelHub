param([switch]$Test)

$ErrorActionPreference = 'Stop'
$projectDirectory = Split-Path -Parent $PSScriptRoot
Push-Location -LiteralPath $projectDirectory
try {
    $python = '.\.venv\Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $python)) { throw 'Create the Python virtual environment before starting the database.' }

    $endpoint = docker context inspect --format '{{.Endpoints.docker.Host}}'
    if ($LASTEXITCODE -ne 0 -or $endpoint -notlike 'npipe:////./pipe/*' -or
        ($env:DOCKER_HOST -and $env:DOCKER_HOST -notlike 'npipe:////./pipe/*')) {
        throw 'Use a local Docker Desktop context on this computer.'
    }

    if (-not (Test-Path -LiteralPath '.env')) {
        $devPassword, $testPassword, $secret = & $python -c 'import secrets; print(secrets.token_hex(24), secrets.token_hex(24), secrets.token_hex(32), sep=chr(10))'
        if ($LASTEXITCODE -ne 0 -or -not $secret) { throw 'Could not generate local database credentials.' }
        $settings = @(
            "POSTGRES_PASSWORD=$devPassword"
            "DATABASE_URL=postgresql+psycopg://modelhub:$devPassword@127.0.0.1:54329/modelhub_dev"
            "SECRET_KEY=$secret"
            "TEST_POSTGRES_PASSWORD=$testPassword"
            "TEST_DATABASE_URL=postgresql+psycopg://modelhub_test:$testPassword@127.0.0.1:54330/modelhub_test"
        )
        New-Item -Path '.env' -ItemType File -Value (($settings -join "`n") + "`n") | Out-Null
    }

    $profile = 'dev'
    $username = 'modelhub'
    $port = 54329
    $passwordKey = 'POSTGRES_PASSWORD'
    if ($Test) {
        $profile = 'test'
        $username = 'modelhub_test'
        $port = 54330
        $passwordKey = 'TEST_POSTGRES_PASSWORD'
    }

    $database = "modelhub_$profile"
    $name = "modelhub-phase2-$profile-db"
    $volume = "modelhub-phase2-$profile-data"
    $label = 'org.modelhub.phase2'
    $image = 'postgres:16-alpine'
    $password = & $python -c "from dotenv import dotenv_values; import sys; print(dotenv_values('.env').get(sys.argv[1]) or '')" $passwordKey
    if ($LASTEXITCODE -ne 0 -or -not $password -or $password.StartsWith('replace_with_')) {
        throw "Set $passwordKey in .env before starting PostgreSQL."
    }

    $existing = docker container ls --all --filter "name=^/$name$" --format '{{.Names}}'
    if ($LASTEXITCODE -ne 0) { throw 'Start Docker Desktop and wait for its engine to be ready.' }
    if ($existing) {
        $owner = docker inspect --format '{{index .Config.Labels "org.modelhub.phase2"}}' $name
        $binding = docker inspect --format '{{range index .HostConfig.PortBindings "5432/tcp"}}{{.HostIp}}:{{.HostPort}}{{end}}' $name
        $databaseImage = docker inspect --format '{{.Config.Image}}' $name
        if ($owner -ne $profile -or $binding -ne "127.0.0.1:$port" -or $databaseImage -ne $image) {
            throw "The container named $name does not match the expected ModelHub database."
        }
        docker start $name | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "Could not start $name." }
    } else {
        if (Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue) {
            throw "Port $port is already in use. Free it before creating $name."
        }
        $existingVolume = docker volume ls --filter "name=^$volume$" --format '{{.Name}}'
        if ($LASTEXITCODE -ne 0) { throw 'Could not check local Docker volumes.' }
        if ($existingVolume) {
            $volumeOwner = docker volume inspect --format '{{index .Labels "org.modelhub.phase2"}}' $volume
            if ($volumeOwner -ne $profile) { throw "The volume named $volume is already used by another setup." }
        } else {
            docker volume create --label "$label=$profile" $volume | Out-Null
            if ($LASTEXITCODE -ne 0) { throw "Could not create $volume." }
        }
        $priorPassword = $env:POSTGRES_PASSWORD
        try {
            $env:POSTGRES_PASSWORD = $password
            docker run --detach --name $name --label "$label=$profile" `
                --publish "127.0.0.1:${port}:5432" --mount "type=volume,source=$volume,target=/var/lib/postgresql/data" `
                --env "POSTGRES_USER=$username" --env "POSTGRES_DB=$database" --env POSTGRES_PASSWORD $image | Out-Null
            if ($LASTEXITCODE -ne 0) { throw "Could not create $name." }
        } finally {
            $env:POSTGRES_PASSWORD = $priorPassword
        }
    }

    for ($attempt = 0; $attempt -lt 45; $attempt++) {
        docker exec $name pg_isready -q -h 127.0.0.1 -U $username -d $database
        if ($LASTEXITCODE -eq 0) {
            Write-Output "PostgreSQL 16 is ready on 127.0.0.1:$port ($database)."
            return
        }
        Start-Sleep -Seconds 1
    }
    throw "PostgreSQL is still starting. Check the logs for $name."
} finally {
    Pop-Location
}

param([Parameter(Mandatory)][string]$Destination)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$target = [IO.Path]::GetFullPath($Destination)
if ($target.StartsWith($repo + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase) -or $target -eq $repo) {
    throw 'Use a dedicated directory outside the repository.'
}
if (!(Test-Path -LiteralPath $target)) {
    New-Item -ItemType Directory -Path $target | Out-Null
}
foreach ($directory in @('app', 'migrations')) {
    Copy-Item -LiteralPath (Join-Path $repo $directory) -Destination $target -Recurse -Force
}
foreach ($name in @('access.py','service.py','server.py','bootstrap.py','agent.html','vercel.json','.vercelignore','.env.example','.python-version','Dockerfile')) {
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot $name) -Destination $target -Force
}
$core = [IO.File]::ReadAllText((Join-Path $repo 'requirements.txt'))
$bonus = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'requirements.txt'))
[IO.File]::WriteAllText((Join-Path $target 'requirements.txt'), $core.TrimEnd() + [Environment]::NewLine + $bonus)
Write-Output "ModelHub MCP build context: $target"

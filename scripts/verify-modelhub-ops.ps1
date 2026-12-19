[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidatePattern('^[a-z]{2}(-gov)?-[a-z]+-\d$')]
    [string]$Region,

    [Parameter(Mandatory = $true)]
    [ValidatePattern('^i-[0-9a-f]{8,17}$')]
    [string]$InstanceId,

    [Parameter(Mandatory = $true)]
    [ValidatePattern('^[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]$')]
    [string]$BucketName,

    [string]$Prefix = 'experiments/',

    [Parameter(Mandatory = $true)]
    [ValidatePattern('^\d{12}$')]
    [string]$ExpectedAccountId,

    [string]$Profile
)

$ErrorActionPreference = 'Stop'
$globalArgs = @('--no-cli-pager')
if ($Profile) {
    $globalArgs += @('--profile', $Profile)
}

function Invoke-ReadOnlyAwsJson {
    param(
        [Parameter(Mandatory = $true)][string]$Label,
        [Parameter(Mandatory = $true)][string[]]$Arguments
    )

    try {
        $raw = & aws @globalArgs @Arguments --output json 2>$null
        $exitCode = $LASTEXITCODE
    }
    catch {
        $raw = @()
        $exitCode = 1
    }
    if ($exitCode -ne 0) {
        return [pscustomobject]@{
            Name = $Label
            Succeeded = $false
            Data = $null
            Note = "AWS CLI exited with code $exitCode. Check the selected account, region, resource ID, and read permissions. No resource changes were requested."
        }
    }

    try {
        $jsonText = ($raw -join "`n").Trim()
        $data = if ($jsonText) { ConvertFrom-Json -InputObject $jsonText } else { $null }
        return [pscustomobject]@{
            Name = $Label
            Succeeded = $true
            Data = $data
            Note = 'Read-only query completed.'
        }
    }
    catch {
        return [pscustomobject]@{
            Name = $Label
            Succeeded = $false
            Data = $null
            Note = 'AWS CLI returned output that could not be parsed as JSON.'
        }
    }
}

$identity = Invoke-ReadOnlyAwsJson -Label 'AWS identity' -Arguments @('sts', 'get-caller-identity', '--query', 'Account')
if (-not $identity.Succeeded -or [string]$identity.Data -ne $ExpectedAccountId) {
    Write-Error 'Account verification failed or the active account did not match ExpectedAccountId. No resource queries were run.'
    exit 2
}

$now = (Get-Date).ToUniversalTime()
$start = $now.AddHours(-1).ToString('yyyy-MM-ddTHH:mm:ssZ')
$end = $now.ToString('yyyy-MM-ddTHH:mm:ssZ')
$checks = [System.Collections.Generic.List[object]]::new()

$instance = Invoke-ReadOnlyAwsJson -Label 'EC2 instance description' -Arguments @(
    'ec2', 'describe-instances', '--region', $Region, '--instance-ids', $InstanceId,
    '--query', 'Reservations[0].Instances[0].{InstanceId:InstanceId,State:State.Name,Type:InstanceType,AZ:Placement.AvailabilityZone}'
)
$checks.Add($instance)

$status = Invoke-ReadOnlyAwsJson -Label 'EC2 status checks' -Arguments @(
    'ec2', 'describe-instance-status', '--region', $Region, '--instance-ids', $InstanceId,
    '--query', 'InstanceStatuses[0].{Instance:InstanceStatus.Status,System:SystemStatus.Status}'
)
$checks.Add($status)

$cpu = Invoke-ReadOnlyAwsJson -Label 'CloudWatch CPU metrics (last hour)' -Arguments @(
    'cloudwatch', 'get-metric-statistics', '--region', $Region,
    '--namespace', 'AWS/EC2', '--metric-name', 'CPUUtilization',
    '--dimensions', "Name=InstanceId,Value=$InstanceId",
    '--start-time', $start, '--end-time', $end, '--period', '300',
    '--statistics', 'Average', 'Maximum'
)
if ($cpu.Succeeded) {
    $points = @($cpu.Data.Datapoints | Sort-Object Timestamp)
    $cpu.Data = [pscustomobject]@{
        WindowStartUtc = $start
        WindowEndUtc = $end
        DatapointCount = $points.Count
        LatestDatapoint = if ($points.Count -gt 0) { $points[-1] } else { $null }
        Note = if ($points.Count -gt 0) { 'Metrics returned.' } else { 'No datapoints in this window; check instance activity and CloudWatch permissions.' }
    }
}
$checks.Add($cpu)

$versioning = Invoke-ReadOnlyAwsJson -Label 'S3 bucket versioning' -Arguments @(
    's3api', 'get-bucket-versioning', '--region', $Region, '--bucket', $BucketName
)
$checks.Add($versioning)

$versions = Invoke-ReadOnlyAwsJson -Label 'S3 object versions (up to 10)' -Arguments @(
    's3api', 'list-object-versions', '--region', $Region, '--bucket', $BucketName,
    '--prefix', $Prefix, '--max-keys', '10',
    '--query', '{Versions:Versions[].{Key:Key,IsLatest:IsLatest,LastModified:LastModified},DeleteMarkers:DeleteMarkers[].{Key:Key,IsLatest:IsLatest}}'
)
$checks.Add($versions)

$report = [ordered]@{
    GeneratedUtc = $now.ToString('yyyy-MM-ddTHH:mm:ssZ')
    Region = $Region
    AccountCheck = 'Matched expected account; account ID redacted.'
    Operations = @($checks | ForEach-Object {
        [ordered]@{
            Name = $_.Name
            Status = if ($_.Succeeded) { 'PASS' } else { 'ERROR' }
            Result = $_.Data
            Note = $_.Note
        }
    })
}
$report | ConvertTo-Json -Depth 8

if (@($checks | Where-Object { -not $_.Succeeded }).Count -gt 0) {
    exit 1
}

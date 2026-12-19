
param(
    [Parameter(Mandatory = $true)]
    [string]$Region,

    [Parameter(Mandatory = $true)]
    [string]$InstanceId
)

Write-Host "`n=== ModelHub EC2 Verification ===" -ForegroundColor Cyan

try {
    $result = aws ec2 describe-instances `
        --region $Region `
        --instance-ids $InstanceId `
        --query "Reservations[].Instances[].{InstanceId:InstanceId,State:State.Name,Type:InstanceType,AZ:Placement.AvailabilityZone}" `
        --output json

    if ($LASTEXITCODE -ne 0) {
        throw "AWS CLI command failed. Check your AWS credentials, region, and instance ID."
    }

    $instance = $result | ConvertFrom-Json

    if (-not $instance) {
        throw "No matching EC2 instance was returned."
    }

    $instance | Format-Table -AutoSize

    Write-Host "Verification completed successfully." -ForegroundColor Green
}
catch {
    Write-Host "Verification failed: $_" -ForegroundColor Red
    exit 1
}

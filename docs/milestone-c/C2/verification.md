# C2 live verification

Use the authorized ModelHub Learner Lab session in `us-east-1`. Identify the instance by ID and confirm the account matches the owner in the [B5 account record](../../milestone-b/B5/README.md#5-ec2-read-only-verification). Capture the current instance state, EC2 health, VPC, subnet, all attached security groups and their inbound/outbound rules, and route table associations for both subnets. Record the public IPv4 privately because stop/start can change it.

On the approved HTTP client, open the current instance address in a browser. Confirm the app responds and complete one synthetic run comparison for T1. From the same client, run a TCP test against PostgreSQL. The successful HTTP check is the reachability control for the database probe.

```powershell
$ec2Ip = Read-Host 'Current EC2 public IPv4'
Test-NetConnection -ComputerName $ec2Ip -Port 80 -InformationLevel Quiet
Test-NetConnection -ComputerName $ec2Ip -Port 5432 -InformationLevel Quiet
```

Expect `True` for TCP 80 and `False` for TCP 5432. Confirm that TCP 5432 is unpublished and that the instance's attached groups contain no ingress rule permitting the probe.

On the approved SSH client, verify TCP 22 as a same-window control. Repeat from a second network whose public address is outside every attached SSH rule. Expect `True` from the approved source and `False` from the unapproved source.

```powershell
$ec2Ip = Read-Host 'Current EC2 public IPv4'
Test-NetConnection -ComputerName $ec2Ip -Port 22 -InformationLevel Quiet
```

Record the UTC timestamp, test source classification, command or browser path, expected result, actual result and pass/fail status. Save the relevant screenshots or command output alongside the C2 README and link each result there. Mask public and source IPv4 values in published artifacts while keeping the source prefix lengths and rule identifiers visible.

[AWS EC2 status checks](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-instance-status.html) · [VPC route table examples](https://docs.aws.amazon.com/vpc/latest/userguide/route-table-options.html)
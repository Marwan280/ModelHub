# B5 â€“ AWS CLI Automation and Cost Verification

**Owner:** Ahmed
**Milestone:** B â€“ B5
**Date:** December 18, 2026
**AWS Region:** `us-east-1`

## 1. Objective

B5 focuses on AWS CLI configuration, environment verification, read-only EC2 checks, repeatable verification commands, and initial cost monitoring.

## 2. AWS CLI Setup

AWS CLI version `2.44.3` was installed and configured successfully.

The configured default region is `us-east-1`, and the output format is `json`.

## 3. AWS Identity Verification

The following command was executed successfully:

```bash
aws sts get-caller-identity
```

The returned account was:

`461595581525`

This confirms that the AWS CLI session is authenticated using the contributor's own AWS Academy Learner Lab account.

## 4. Region Verification

The following command was used:

```bash
aws configure get region
```

**Result:** `us-east-1`

## 5. EC2 Read-Only Verification

The ModelHub EC2 instance was verified by Marwan Hossam using the ModelHub owner's AWS Academy Learner Lab account.

**Verified resource:**

- Instance ID: `i-0b698b3dd4f5bb49d`
- Instance type: `t3.small`
- Region: `us-east-1`
- Availability Zone: `us-east-1a`
- State: `running`

The original verification output is stored in:

`evidence/ec2-verification.txt`

**Account distinction:**

The EC2 instance belongs to the owner's AWS account (`156916704790`), not the B5 contributor's account (`461595581525`).

The `InvalidInstanceID.NotFound` response when querying from the contributor's account was expected because the instance belongs to a different AWS account.

## 6. Repeatable EC2 Verification Script

A PowerShell script was created:

`scripts/verify-ec2.ps1`

The script accepts two parameters:

- `Region`: AWS region.
- `InstanceId`: EC2 instance ID.

It uses the AWS CLI `describe-instances` operation to retrieve:

- Instance ID
- Instance state
- Instance type
- Availability Zone

The operation is read-only and does not modify AWS resources.

### Usage

Run the script from the repository root:

```powershell
.\scripts\verify-ec2.ps1 -Region "us-east-1" -InstanceId "i-0b698b3dd4f5bb49d"
```

**Expected result:**

A table containing the instance ID, state, type, and availability zone.

For the ModelHub instance, the previously verified values are:

- State: `running`
- Type: `t3.small`
- Availability Zone: `us-east-1a`

**Error handling:**

The script reports an error if the AWS CLI command fails or no matching instance is returned.

**Important:** The script must be executed using an AWS account that has permission to describe the target instance. The ModelHub instance belongs to the owner's account, so the contributor's account cannot independently retrieve it.

### Script Validation

PowerShell syntax validation was completed successfully with no reported syntax errors.

The script has been prepared but has not been executed against the owner's EC2 instance.

## 7. Initial Cost Assumptions and Lab Balance

The B3 documentation records the following EC2 configuration:

- Instance type: `t3.small`
- Root storage: `8 GiB gp3`
- Region: `us-east-1`

### Estimated AWS Cost

The estimate below assumes Linux/Unix On-Demand pricing in US East (N. Virginia), with 730 running hours per month.

| Cost component | Calculation | Estimated cost |
|---|---:|---:|
| EC2 `t3.small` | 730 Ã— `$0.0209` | `$15.26/month` |
| EBS `8 GiB gp3` | 8 Ã— `$0.08` | `$0.64/month` |
| **Estimated total** | | **`$15.90/month`** |

This is an initial estimate, not an actual AWS invoice. It excludes data transfer, public IPv4 charges, snapshots, additional EBS performance, taxes, and possible T3 Unlimited CPU credit charges.

EBS storage may continue to incur charges while the EC2 instance is stopped if the volume is retained.

### AWS Academy Learner Lab Balance

The dashboard displayed the following values on December 18, 2026:

- Lab budget: `$50`
- Used balance: `$0`
- Remaining balance: `$50`

The previous lab session was ended afterward, and a new session was started.

**Note:** The Learner Lab balance is separate from the estimated EC2 cost and is not an AWS billing invoice.

## 8. Resource Shutdown Checklist

After the B tests and agreed demonstration:

1. Confirm with the resource owner that the EC2 instance is no longer needed.
2. Stop the EC2 instance.
3. Verify that its state changes to `stopped`.
4. Check whether any other billable resources remain.
5. Confirm the final Learner Lab usage.

**Important:** The B5 contributor does not own the EC2 instance and must not stop it without the owner's agreement.

## 9. Evidence and Status

| Item | Status |
|---|---|
| AWS CLI installation | Completed |
| AWS CLI configuration | Completed |
| Identity verification | Completed |
| Region verification | Completed |
| EC2 read-only evidence | Completed â€“ owner account |
| Repeatable PowerShell script | Created |
| PowerShell syntax validation | Passed |
| Initial cost assumptions | Documented |
| Estimated AWS cost | Calculated |
| Lab balance record | Recorded |
| Shutdown checklist | Drafted |

## 10. Evidence Location

- `evidence/ec2-verification.txt`
- `scripts/verify-ec2.ps1`

## 11. Conclusion

The initial B5 AWS CLI setup and verification activities have been completed.

The contributor's AWS identity and region were verified independently. The ModelHub EC2 instance details were confirmed using the owner's AWS Academy Learner Lab account.

A repeatable PowerShell verification script was prepared and passed syntax validation.

The initial AWS cost estimate, Learner Lab balance, and resource shutdown checklist were documented.

This document records the B5 work completed within Milestone B.

## Milestone C cost update

The B5 checkpoint estimate of $15.90/month covers the EC2 instance and its 8 GiB root volume only. The [C5 estimate](../../milestone-c/C5/README.md#cost-estimate) carries the assumptions forward for the C3 10 GiB data volume and one in-use public IPv4 address. Under the documented 730-hour example, that changes the estimated base by $4.45/month ($0.80 for the data volume and $3.65 for the public IPv4 address), to $20.35/month before snapshots, S3 usage, requests, transfer, and CPU credits. The December 18 Learner Lab balance is historical dashboard evidence, not a current balance or billing invoice.

## Live owner-account verification - December 19, 2026

The authorized Marwan Learner Lab CloudShell session was checked with STS and matched the owner account before read-only resource queries. The account identifier is omitted here. The current evidence is in [the December 19 record](evidence/ec2-verification-2026-12-19.txt). The EC2 describe operation returned:

| Field | Result |
|---|---|
| Instance ID | i-0b698b3dd4f5bb49d |
| State | running |
| Instance type | t3.small |
| Availability Zone | us-east-1a |
| Instance status | ok |
| System status | ok |

This was an equivalent manual AWS CLI verification in CloudShell. The contributor's local verify-ec2.ps1 was not run verbatim against the owner's session. The earlier December 18 EC2 evidence remains a separate historical record.

The B5 estimate of $15.90/month covers the EC2 instance and 8 GiB root volume. C5 adds the documented 10 GiB data volume and in-use public IPv4 assumption, giving a $20.35/month base estimate. December 19 Cost Explorer showed $0.4634699439 USD for the entire Learner Lab account through December 19; this account-wide actual is not ModelHub-attributed billing.

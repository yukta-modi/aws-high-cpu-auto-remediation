## Project Overview
This project implements an automated CPU utilization monitoring and remediation solution on AWS.
Amazon CloudWatch monitors CPU utilization of an EC2 instance and triggers an AWS Lambda function when CPU usage exceeds the configured threshold. The Lambda function uses AWS Systems Manager (SSM) Run Command to remotely identify and terminate the highest CPU-consuming process on the target EC2 instance.
The solution eliminates the need for direct SSH connections from Lambda to EC2 and demonstrates an event-driven approach to automated infrastructure remediation.


## Architecture
**AWS Services Used:**
- **Amazon EC2:** Hosts the Linux-based application environment.
- **Amazon CloudWatch:** Monitors CPU utilization and triggers alarms.
- **AWS Lambda:** Executes automated remediation logic using Python.
- **AWS Systems Manager (SSM):** Runs shell commands remotely on the EC2 instance.
- **AWS IAM:** Manages permissions and secure communication between AWS services.


### Workflow
1. Launch an Amazon Linux 2023 EC2 instance with an appropriate IAM instance role.
2. Configure an Amazon CloudWatch alarm to monitor EC2 CPU utilization.
3. Trigger the alarm when average CPU utilization exceeds 85% for 5 consecutive evaluation periods.
4. CloudWatch invokes the `KillHighCPUProcess` Lambda function.
5. Lambda identifies the target EC2 instance from the alarm event.
6. Lambda invokes AWS Systems Manager Run Command.
7. SSM executes a shell script on the EC2 instance to identify the highest CPU-consuming process.
8. The identified process is terminated automatically.
9. Verify the remediation by checking the running processes on the EC2 instance.


## Implementation Details
### 1. EC2 Configuration
- Launched an Amazon Linux 2023 EC2 instance.
- Created and attached an IAM role with the `AmazonSSMManagedInstanceCore` policy.
- Tagged the instance with `AutoRemediate=True`.
  
### 2. IAM Configuration
Created two IAM roles:
**EC2-SSM-Core-Role**
- Allows the EC2 instance to communicate with AWS Systems Manager.
**Lambda-EC2-Remediation-Role**
- Allows Lambda to send SSM Run Commands.
- Allows EC2 instance description operations.
- Allows Lambda to publish execution logs to CloudWatch Logs.

### 3. Lambda Function
Created a Python-based Lambda function named `KillHighCPUProcess`.
Key responsibilities:
- Processes CloudWatch alarm events.
- Extracts the target EC2 instance ID.
- Uses the Boto3 SDK to interact with AWS Systems Manager.
- Executes a remote Bash script through SSM Run Command.
- Logs execution details and command IDs.

### 4. CloudWatch Alarm
Configured a CloudWatch alarm with the following settings:
| Configuration | Value |
| Metric | CPUUtilization |
| Statistic | Average |
| Period | 1 minute |
| Threshold | Greater than 85% |
| Evaluation Datapoints | 5 out of 5 |
| Alarm State | In Alarm |
| Action | Invoke Lambda |

### 5. High CPU Load Simulation
Simulated sustained CPU utilization using the following Bash command:
```bash
for i in $(seq 1 $(nproc)); do yes > /dev/null & done
```
This generates CPU-intensive background processes across the available CPU cores.
The CloudWatch alarm detects the increased utilization and initiates the automated remediation workflow.


## Testing & Verification
The solution was tested by intentionally generating high CPU utilization on the EC2 instance.
**Expected verification workflow:**
- Monitor CPU utilization through Amazon CloudWatch.
- Observe the alarm transition to the `In Alarm` state.
- Verify Lambda invocation through CloudWatch Logs.
- Check the SSM Run Command execution status.
- Run the following command on EC2 to verify process termination:
```bash
ps aux | grep yes
```
The `yes` processes should no longer be running after successful remediation.


## Security Considerations
- Used IAM roles to grant service-to-service permissions.
- Used AWS Systems Manager instead of establishing direct SSH connections from Lambda.
- Enabled CloudWatch logging for Lambda execution monitoring.
- Used instance-specific targeting through the CloudWatch alarm event.


**Production consideration:** The current demonstration terminates the highest CPU-consuming process. In production, process allowlists, exclusion rules, command timeouts, approval mechanisms, and additional safeguards should be implemented to avoid terminating critical system processes.


## Key Learnings
- Configuring IAM roles and policies for AWS services.
- Monitoring EC2 metrics using Amazon CloudWatch.
- Creating CloudWatch alarms and configuring Lambda triggers.
- Developing AWS Lambda functions using Python and Boto3.
- Executing remote commands using AWS Systems Manager Run Command.
- Implementing event-driven automation.
- Simulating and troubleshooting high CPU utilization.
- Building automated infrastructure remediation workflows.


## Technologies Used
`AWS EC2` | `AWS Lambda` | `Amazon CloudWatch` | `AWS Systems Manager (SSM)` | `AWS IAM` | `Python 3.12` | `Boto3` | `Linux` | `Bash`

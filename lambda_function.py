import json
import boto3
import os

ssm = boto3.client("ssm")

def get_instance_id(event):

    # Format 1: Direct CloudWatch alarm -> Lambda
    alarm_data = event.get("alarmData", {})

    # Format 2: EventBridge alarm event
    detail = event.get("detail", {})

    configurations = [
        alarm_data.get("configuration", {}),
        detail.get("configuration", {})
    ]

    for config in configurations:

        metrics = config.get("metrics", [])

        for metric in metrics:

            metric_stat = metric.get("metricStat", {})
            metric_data = metric_stat.get("metric", {})
            dimensions = metric_data.get("dimensions", {})

            # Normal CloudWatch metric dimensions: dictionary
            if isinstance(dimensions, dict):
                instance_id = dimensions.get("InstanceId")

                if instance_id:
                    return instance_id

            # Also support list-style dimensions
            elif isinstance(dimensions, list):
                for dim in dimensions:
                    if dim.get("name") == "InstanceId":
                        return dim.get("value")

    # Manual testing fallback
    return os.environ.get("TARGET_INSTANCE_ID")

def lambda_handler(event, context):

    print("Received event:")
    print(json.dumps(event))

    # Check alarm state
    state = (
        event.get("alarmData", {}).get("state", {}).get("value")
        or event.get("detail", {}).get("state", {}).get("value")
    )

    if state and state != "ALARM":
        print(f"Alarm state is {state}. No remediation required.")
        return {
            "statusCode": 200,
            "body": "No remediation required"
        }

    instance_id = get_instance_id(event)

    if not instance_id:
        raise ValueError("EC2 Instance ID not found in event")

    print(f"Target EC2 Instance: {instance_id}")

    # Lab-only remediation:
    # Terminate all processes named 'yes'
    remediation_script = [
        "echo 'Starting CPU remediation'",
        "echo 'Finding test CPU processes'",
        "pgrep -a -x yes || true",
        "pkill -TERM -x yes || true",
        "sleep 2",
        "pkill -KILL -x yes || true",
        "echo 'Checking remaining test processes'",
        "pgrep -a -x yes || echo 'No yes processes remain'",
        "echo 'Remediation completed'"
    ]

    response = ssm.send_command(
        InstanceIds=[instance_id],
        DocumentName="AWS-RunShellScript",
        Parameters={
            "commands": remediation_script
        },
        Comment="Automated high CPU lab remediation"
    )

    command_id = response["Command"]["CommandId"]

    print(f"SSM Command ID: {command_id}")

    return {
        "statusCode": 200,
        "body": json.dumps({
            "instance_id": instance_id,
            "command_id": command_id,
            "message": "Remediation command submitted"
        })
    }

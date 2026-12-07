#!/bin/bash
# Simulates sustained 100% CPU load to trigger the CloudWatch alarm.
# Run this ON the EC2 instance (via SSM Session Manager or EC2 Instance Connect).

# Start one 'yes' process per CPU core, discarding output
for i in $(seq 1 $(nproc)); do
  yes > /dev/null &
done

echo "Check with: ps aux | grep yes"
echo "Alarm should enter ALARM state after about 5 minutes."

# Manual cleanup if the remediation does not run:
#   pkill yes

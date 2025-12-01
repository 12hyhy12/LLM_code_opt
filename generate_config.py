#------------
# usage: python generate_config.py "./render" -c tmp_config.yaml -p render.cu
# It will first call collector.py to execute "./render" and collect metrics with Nsight Compute and store it in metric.csv
# Then it will call dp_plan.py to load the program and the metric.csv to the LLM and store the suggestions from the LLM in report.md
# Remember to edit the Openai API key and base in dp_plan.py
# Last it will call addconfig.py to put the suggestions from the LLM in system message in the config yaml which will be passed to Openevolve.
#------------

import argparse
import subprocess
import os
import sys
import shlex
from datetime import datetime

LOG_FILE = "tool.log"


def log(msg):
    """Log to both console and file."""
    print(msg)
    with open(LOG_FILE, "a") as f:
        f.write(msg + "\n")


def run_cmd(cmd, shell=False):
    log(f"\n Running: {cmd if isinstance(cmd, str) else ' '.join(cmd)}")
    try:
        result = subprocess.run(
            cmd,
            shell=shell,
            check=True,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        if result.stdout:
            log(result.stdout.strip())
        if result.stderr:
            log("STDERR:\n" + result.stderr.strip())
        log(" Done.")
        return result
    except subprocess.CalledProcessError as e:
        log(f" Command failed: {e}\n{e.stderr}")
        sys.exit(1)


def main():
    # Reset log file
    with open(LOG_FILE, "w") as f:
        f.write(f"=== Tool started at {datetime.now()} ===\n")

    parser = argparse.ArgumentParser(
        description="Run render, dp_plan, and addconfig with program command string."
    )

    parser.add_argument(
        "cmd",
        help='Full command to run program, e.g. "./render --size 100 --it 1"',
        type=str
    )
    parser.add_argument("-p", "--program", default="")
    parser.add_argument("-m", "--metric", default="metric.csv")
    parser.add_argument("-c", "--config", default="tmp_config.yaml")
    parser.add_argument("-o", "--output", default="report.md")

    args = parser.parse_args()

    log("\n=== Execution Summary ===")
    log(f"Full program command: {args.cmd}")
    log(f"Metric file: {args.metric}")
    log(f"Config file: {args.config}")
    log(f"Report output: {args.output}")

    # Step 1: Run the program with its full arguments
    collector_call = f'python collector.py "{args.cmd}"'
    run_cmd(collector_call, shell=True)

    # Step 2: Run dp_plan.py
    cmd2 = (
        f"python dp_plan.py "
        f"-p {args.program} -m {args.metric} "
        f"-o {args.output}"
    )
    run_cmd(cmd2, shell=True)

    # Step 3: Run addconfig.py
    run_cmd(["python", "addconfig.py", args.config])

    log("\n All steps completed successfully.")
    log(f"Log saved to: {os.path.abspath(LOG_FILE)}")


if __name__ == "__main__":
    main()

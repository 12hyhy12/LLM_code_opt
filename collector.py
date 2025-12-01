import sys
# load ncu_report.py
# Please replace it with /path/to/nsight-compute/*/extras/python/
sys.path.append("/opt/nvidia/nsight-compute/2024.1.0/extras/python/")

import subprocess
import shlex
import ncu_report
import time
import os
import csv

# ------------------------
# kernel detection
# replace the keywords with the name of target kernel
# ------------------------

KEYWORDS = ["renderCUDA"]

def is_target_kernel(kernel_name):
    return any(k in kernel_name for k in KEYWORDS)


# ------------------------
# Run Nsight Compute
# ------------------------
def run_ncu_and_get_report(cmd_str):
    timestamp = int(time.time())
    rep_name = f"ncu_run_{timestamp}.ncu-rep"

    ncu_cmd = [
        "ncu",
        "--set", "full",
        "--export", rep_name
    ]

    ncu_cmd.extend(shlex.split(cmd_str))

    print("\n[Running Nsight Compute]:")
    print(" ".join(ncu_cmd))

    subprocess.run(ncu_cmd, check=True)

    if not os.path.exists(rep_name):
        raise RuntimeError("Failed to generate .ncu-rep")

    print(f"\n Nsight Compute report saved: {rep_name}")
    return rep_name


# ------------------------
# Parse metrics from ncu_report
# ------------------------
def process_report(rep_path):
    report = ncu_report.load_report(rep_path)
    kernels = report[0]

    target_kernel = None
    for kernel in kernels:
        if is_target_kernel(str(kernel)):
            target_kernel = kernel
            print(f"\n Found Kernel: {str(kernel)}\n")
            break

    if not target_kernel:
        print(" No kernel detected. Modify KEYWORDS.")
        sys.exit(1)

    k = target_kernel

    # Compute FLOPs/sec and AI using per-cycle values
    fadd = k["smsp__sass_thread_inst_executed_op_fadd_pred_on.sum.per_cycle_elapsed"].value()
    fmul = k["smsp__sass_thread_inst_executed_op_fmul_pred_on.sum.per_cycle_elapsed"].value()
    ffma = k["derived__smsp__sass_thread_inst_executed_op_ffma_pred_on_x2"].value()

    cycles_per_sec = k["smsp__cycles_elapsed.avg.per_second"].value()
    dram_bytes_sec = k["dram__bytes.sum.per_second"].value()

    achieved_work = (fadd + fmul + ffma) * cycles_per_sec
    arithmetic_intensity = achieved_work / dram_bytes_sec
    performance_tflops = achieved_work / 1e12

    # # Compute AI on machine

    # peak_perf_flops = float(report.query("device__attribute_computecapability_peak_flops_fp32"))   # FLOP/s
    # peak_bw_bytes = float(report.query("device__attribute_memory_throughput"))        # Byte/s

    # # Convert units
    # peak_perf_tflops = peak_perf_flops / 1e12       # TFLOP/s
    # peak_bw_gb = peak_bw_bytes / 1e9                # GB/s

    # # Machine Arithmetic Intensity
    # machine_ai = peak_perf_flops / peak_bw_bytes    # FLOP/Byte

    # Additional metrics
    values = {
        "Warp cycles per issued instruction": k["smsp__average_warp_latency_per_inst_issued.ratio"].value(),
        "Theoretical occupancy (warps)": k["sm__maximum_warps_per_active_cycle_pct"].value(),
        "Achieved occupancy (%)": k["sm__warps_active.avg.pct_of_peak_sustained_active"].value(),
        "Stall Not Selected": k["smsp__average_warps_issue_stalled_not_selected_per_issue_active.ratio"].value(),
        "Stall Wait": k["smsp__average_warps_issue_stalled_wait_per_issue_active.ratio"].value(),
        "Stall Barrier": k["smsp__average_warps_issue_stalled_barrier_per_issue_active.ratio"].value(),
        "Stall Short Scoreboard": k["smsp__average_warps_issue_stalled_short_scoreboard_per_issue_active.ratio"].value(),
        "Stall Selected": k["smsp__average_warps_issue_stalled_selected_per_issue_active.ratio"].value(),
        "Stall Math Pipe Throttle": k["smsp__average_warps_issue_stalled_math_pipe_throttle_per_issue_active.ratio"].value(),
        "ALU Utilization (%)": k["sm__pipe_alu_cycles_active.avg.pct_of_peak_sustained_active"].value(),
    }

    # ------------------------
    # Write metric.txt
    # ------------------------
    with open("metric.csv", "w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        
        writer.writerow(["Metric", "Value"])  # Header row
        
        writer.writerow(["Kernel Name", k.name()])
        writer.writerow(["Arithmetic Intensity (FLOP/Byte)", f"{arithmetic_intensity:.2f}"])
        writer.writerow(["Performance (TFLOP/s)", f"{performance_tflops:.2f}"])
        #writer.writerow(["Machine Arithmetic Intensity (FLOP/Byte)", f"{machine_ai:.2f}"])
        #writer.writerow(["Machine Peak Performance (TFLOP/s)", f"{peak_perf_tflops:.2f}"])
        writer.writerow(["Warp cycles per issued instruction", f"{values['Warp cycles per issued instruction']:.2f}"])
        writer.writerow(["Theoretical occupancy (warps)", f"{values['Theoretical occupancy (warps)']:.2f}"])
        writer.writerow(["Achieved occupancy (%)", f"{values['Achieved occupancy (%)']:.2f}"])
        
        writer.writerow([])  # empty line for spacing
        
        writer.writerow(["Stall Not Selected", f"{values['Stall Not Selected']:.2f}"])
        writer.writerow(["Stall Wait", f"{values['Stall Wait']:.2f}"])
        writer.writerow(["Stall Barrier", f"{values['Stall Barrier']:.2f}"])
        writer.writerow(["Stall Short Scoreboard", f"{values['Stall Short Scoreboard']:.2f}"])
        writer.writerow(["Stall Selected", f"{values['Stall Selected']:.2f}"])
        writer.writerow(["Stall Math Pipe Throttle", f"{values['Stall Math Pipe Throttle']:.2f}"])
        
        writer.writerow([])

        writer.writerow(["Highest pipe utilization", f"ALU ({values['ALU Utilization (%)']:.1f}%)"])

    print("\n✔ metric.csv written.\n")


# ------------------------
# MAIN ENTRY
# ------------------------
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python collector.py \"<your program>\"")
        sys.exit(1)

    cmd_str = sys.argv[1]
    rep_file = run_ncu_and_get_report(cmd_str)
    process_report(rep_file)

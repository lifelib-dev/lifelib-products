"""Run a command; print its elapsed time, peak RSS of the children and load averages.

Usage: python timed.py <command> [args...]
"""
import os, resource, subprocess, sys, time
start = time.monotonic()
load0 = os.getloadavg()[0]
rc = subprocess.call(sys.argv[1:])
elapsed = time.monotonic() - start
peak = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024
print(f"[timed] exit {rc}, {elapsed:.1f} s, peak RSS {peak:.0f} MiB, "
      f"load {load0:.2f} at start, {os.getloadavg()[0]:.2f} at end", file=sys.stderr)
sys.exit(rc)

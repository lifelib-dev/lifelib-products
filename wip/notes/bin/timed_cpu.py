"""timed.py, and the children's CPU time (user + system), which load does not inflate."""
import os, resource, subprocess, sys, time
start = time.monotonic()
load0 = os.getloadavg()[0]
rc = subprocess.call(sys.argv[1:])
elapsed = time.monotonic() - start
ru = resource.getrusage(resource.RUSAGE_CHILDREN)
print(f"[timed] exit {rc}, {elapsed:.1f} s, cpu {ru.ru_utime + ru.ru_stime:.1f} s, peak RSS "
      f"{ru.ru_maxrss / 1024:.0f} MiB, load {load0:.2f} at start, {os.getloadavg()[0]:.2f} at end",
      file=sys.stderr)
sys.exit(rc)

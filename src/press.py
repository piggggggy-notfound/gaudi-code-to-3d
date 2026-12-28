"""Pause between rendering batches if available memory is low."""
import subprocess as sp, shutil, time
Mi=1024**2
def guard():
 free=shutil.disk_usage('.').free/Mi
 mem=int(sp.check_output(['memory_pressure','-Q']).split()[-1].rstrip(b'%'))
 if free<1820:raise RuntimeError('storage floor, no new writes')
 if mem<27:
  for z in range(60):
   time.sleep(6)
   mem=int(sp.check_output(['memory_pressure','-Q']).split()[-1].rstrip(b'%'))
   if mem>=30:break
  else:raise RuntimeError('memory pressure, paused')
 return min(mem,99),int(free)

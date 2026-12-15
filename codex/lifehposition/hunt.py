from injection import *
import time
for b in [2,1]:
 while not Path(f'months_field{b}.csv').exists():time.sleep(4)
 time.sleep(1)
 calibration(b)
 project(b)

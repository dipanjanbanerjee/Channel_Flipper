#!/usr/bin/env python3
"""
Channel Axis Flipper for CASA Measurement Sets

Copyright (c) 2025
Dipanjan Banerjee


This script is intended for academic and research use.
Redistribution or modification must retain this notice.
"""

print("=" * 60)
print("Channel Axis Flipper for CASA Measurement Sets")
print("Copyright (c) 2025 Dipanjan Banerjee")
print("For academic and research use only.")
print("=" * 60)

import shutil
from casacore.tables import table
import os

# ------------------------------------------------------------------
# User inputs
# ------------------------------------------------------------------
inms = 'input.ms'   # Input MS
outms = 'output.ms'  # Output MS

# ------------------------------------------------------------------
# 1. Copy the input MS to avoid in-place modification
# ------------------------------------------------------------------
if os.path.exists(outms):
    raise RuntimeError(f"Output MS already exists: {outms}")

print(f"Copying MS: {inms} -> {outms}")
shutil.copytree(inms, outms)

# ------------------------------------------------------------------
# 2. Flip channel axis for visibility-related columns
# ------------------------------------------------------------------
with table(outms, readonly=False) as tb:
    desc = tb.getdesc()

    for col in [
        'DATA',
        'MODEL_DATA',
        'CORRECTED_DATA',
        'FLAG',
        'WEIGHT_SPECTRUM',
        'SIGMA_SPECTRUM'
    ]:
        if col in desc:
            print(f"Flipping channel axis in column: {col}")
            arr = tb.getcol(col)
            tb.putcol(col, arr[:, ::-1, :])

tb.done()

# ------------------------------------------------------------------
# 3. Flip spectral metadata in the SPECTRAL_WINDOW table
# ------------------------------------------------------------------
with table(f'{outms}/SPECTRAL_WINDOW', readonly=False) as spw:
    for col in ['CHAN_FREQ', 'CHAN_WIDTH', 'MEAS_FREQ_REF']:
        if col in spw.colnames():
            print(f"Flipping spectral metadata: {col}")
            arr = spw.getcol(col)

            if arr.ndim == 2:
                for i in range(arr.shape[0]):
                    arr[i] = arr[i, ::-1]
                spw.putcol(col, arr)
            else:
                spw.putcol(col, arr[::-1])

spw.done()

print("All channel data and metadata flipping completed successfully.")

# ------------------------------------------------------------------
# 4. Sanity check (optional)
# ------------------------------------------------------------------
with table(f'{outms}/SPECTRAL_WINDOW') as spw:
    freqs = spw.getcol('CHAN_FREQ')[0]
    print("First 5 channel frequencies:", freqs[:5])
    print("Last 5 channel frequencies :", freqs[-5:])


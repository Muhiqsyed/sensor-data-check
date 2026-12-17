# Sensor Data Check

AI-generated portfolio demo for learning offline sensor-data QA. Inspect one fictional temperature sensor's CSV before using it in a graph. The CLI does not connect to any device or service.

## Try on Windows

Open PowerShell in this folder with Python 3.9 or later installed:

```powershell
py check.py sample.csv --interval 60 --low 0 --high 55
py -m unittest -v
```

Sample output:

```text
Unique readings: 3; notices: 4
line 3: temperature outside configured range (85 C)
line 4: out of order
line 5: duplicate timestamp
gap of 120s after 2026-12-17T09:01:00+00:00
```

Exit codes: 0 means no notices, 1 means review the reported notices (expected for the sample), 2 means an input or CLI error. Input must be UTF-8 CSV with the exact header shown in the sample, an ISO timestamp with offset or Z, and a finite temperature in Celsius. Gaps are measured after sorting unique timestamps; incoming order is checked separately. Duplicate rows are flagged even when their temperatures differ. Bounds are inclusive.

The default range is illustrative, not a hardware specification or safety threshold. This is intended for small fictional exports; it does not repair records, infer causes, validate sensor calibration, or count missing readings. No dependencies beyond Python.

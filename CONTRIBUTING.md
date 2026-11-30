# Contribute

Keep changes specific to H96 Max V58.
Retain existing licences and copyright notices.
Use separate DTSI files for board additions.
Update the generated kernel patch when changing DTSI files.

Run local checks:

```bash
python3 tools/validate.py
python3 -m unittest discover -s tests -v
```

Describe the expected result in each pull request.
Name the tested board, kernel, distribution, and desktop.
State which checks remain incomplete.
Include reproduction steps and relevant logs in issue reports.
Remove passwords, tokens, and personal data from logs.

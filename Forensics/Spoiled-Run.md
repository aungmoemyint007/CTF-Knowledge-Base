# spoiled-run

[HVM handout](https://ctf.openpandora.tech/hvm/handout/spoiled-run) · Forensics · 300 points. Personal case verified against the exhibits. Platform acceptance unknown.

Run `python Solver-Scripts/hvm_spoiled_run.py SPOILED_RUN_SAMPLE_TEAM*.zip` in Bash or pass individual ZIP paths.

Read the memo for unit identity. The alleged cause disagreed with maintenance in all three samples. Select the unique CONSISTENT row. Match that unit and reefer_alarm on the same telematics line. Keep UTC leading zeros and the dock hyphen. Confirm the unit and dock together on the receipt. A unit can appear at multiple docks. Driver docking times precede two alarms by an hour. Sensor reels are unnecessary under the stated rules.

All samples passed the receipt check. Their READMEs specify HVM{cause_HHMM_dock} while the pasted prompt concatenates cause and dock. The personal README independently confirms the time-bearing format. The unique alarm matches the receipt and driver dock. Docking occurred one hour earlier. The solver uses the README format. Personal ZIP SHA-256 `4a835401291a220ec49d7bc0958cf3cbb80b1876ee4e33f4c57ed9912b6c5434`.

## Sample ZIP SHA-256

```
e8f332121bdbe1c28286d3e69ac1e16bcbc37fa455c04346bc952175c61cea83  upload/SPOILED_RUN_SAMPLE_TEAM100.zip
6c0961f9479d0afd755c344f78f5ee7da125bb945198cd7ccdfd2c257a3c48dc  upload/SPOILED_RUN_SAMPLE_TEAM101.zip
bd86c28fd791cee5cfdd623e0d77cebb58d423d5c31fd65d7d8d9b05cc9c4668  upload/SPOILED_RUN_SAMPLE_TEAM102.zip
```

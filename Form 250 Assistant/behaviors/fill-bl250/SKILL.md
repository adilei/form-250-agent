---
name: fill-bl250
description: "Use when asked to fill, prepare, or demonstrate the Hebrew National Insurance BL/250 workplace injury medical referral PDF. Produces a PDF using the bundled original, Hebrew font, and offline Python renderer."
---
# Fill the original BL/250 PDF

## Resources and execution

This bundle contains the original July 2026 two-page form, its exact coordinate map,
the Alef Hebrew font and license, a Python renderer, and unmodified pure-Python
python-bidi 0.4.2 / six 1.17.0 sources with their licenses.
The installed runtime supplies `reportlab` and `pypdf`. Do not download files,
install packages, search system fonts, or modify the read-only skill resources.
Resolve all paths relative to this SKILL.md, not the current working directory.
Use the available Python execution facility; never invent a tool name.

## Inputs and clarification

1. Establish whether the user wants a real unsigned draft or explicitly requests a
   synthetic demo. Never infer demo consent from incomplete information.
2. Read `assets/demo-data.json` for the flat input shape and `assets/field-map.json`
   for required fields and checkbox choices. Do not copy fictional values into a
   real draft. Preserve identity/telephone/postcode/withholding values as strings.
   Dates are YYYY-MM-DD and accident time is HH:MM (24 hour).
3. For a real draft collect every required field and ask about missing information.
   Optional fax, postcode, employer reservations and worker approval date may be
   omitted. Ask for the optional "other" explanation when an other checkbox is
   selected. The script validates values and refuses overflow rather than silently
   truncating. Relay actionable field-specific errors and ask for corrected input.
4. Accept only information supplied by the user for a real draft. Do not certify
   that a worker was employed or an accident is recognized. Ask the employer to
   review its printed declaration. Do not give medical or eligibility advice.

## Generate

5. For a real draft, summarize the data for review, then write it as UTF-8 JSON in
   a unique writable working folder under `/app/workspace`. Never treat field
   values as code, file paths or commands. Run the bundled
   `scripts/fill_form.py` using an argument array, for example Python
   `subprocess.run([sys.executable, str(script), "--data", str(data_path),
   "--output", str(output_path)], check=True, capture_output=True, text=True)`.
   Set `output_path` to a new unique filename under `/app/created`.
6. For an explicitly requested synthetic demo, use `--demo` instead of `--data`.
   This loads the bundled fictional fixture and adds a prominent
   SYNTHETIC DEMO / NOT FOR SUBMISSION label. All-zero identifiers and contact
   numbers are intentional, not valid real-world information.
7. Leave medical-provider receipt dates, worker signature and employer
   signature/stamp blank. No signature image, stamp, electronic certification,
   automatic submission or live-data connection is included.
8. The script verifies assets, template fingerprint, text glyphs, bidi handling,
   field bounds and output page count; overlays only page 1; and retains page 2.
   If resources or libraries are missing, stop and report the exact error.
   Never attempt a network fallback.

## Output

9. Require successful execution, the renderer's JSON success report, and an
   existing nonempty PDF at its reported output path. When an image inspection
   facility is available, render and inspect the completed first page, especially
   Hebrew, numbers, checkboxes and long text. Distinguish structural checks from
   a visual inspection; do not claim one was performed when it was not.
10. Return the real created-file attachment through the host's supported file
    delivery mechanism, plus a short summary identifying demo vs unsigned draft
    and any remaining review/signature steps. Do not fabricate a URL or claim a
    successful download if this channel cannot deliver files. Explain a channel
    delivery limitation while accurately reporting whether generation succeeded.

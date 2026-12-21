# Experimental Form 250 Copilot Studio agent

**Experimental proof of concept. Not production-ready, an official service,
or medical/legal advice.** This example uses a CLI-authored Copilot Studio agent
and offline Python to populate a static Hebrew National Insurance BL/250
workplace-injury medical referral form.

The code can produce incorrect or misplaced content and is tied to one exact
template. A person must review every field and the current official requirements
before any real-world use. Generated documents do not certify employment,
recognize an occupational injury, establish eligibility, or substitute for
required signatures and employer review. There is no submission integration.

## How it works

- The agent selects the `fill-bl250` skill and supplies structured JSON to its
  Python renderer.
- ReportLab draws an overlay using the bundled **Alef** Hebrew font.
- Bundled pure-Python `python-bidi` handles Hebrew/Latin/numeric visual ordering;
  right alignment alone would not be sufficient.
- `pypdf` merges the overlay onto page 1 of the bundled original PDF.
  The explanatory second page is preserved.
- The runtime uses preinstalled `pypdf` and `reportlab`. The skill's font,
  bidirectional-text sources, coordinate map and renderer are deployed as local
  resources. **No runtime downloads, package installation or system-font
  installation are needed.**

This is an overlay approach, not AcroForm filling: the source form is static.
The renderer leaves the medical-provider receipt-date area, worker signature
and employer signature/stamp blank. Demo generation uses fictional data,
all-zero placeholder identifiers and a prominent **NOT FOR SUBMISSION** warning.

## Licensing and distribution

**Distribution is subject to the font's open-source license and all other
applicable third-party terms, not just this repository's license.**

| Material | License / status |
|---|---|
| Original project code and documentation | [MIT](LICENSE) |
| Bundled Alef font | **SIL Open Font License 1.1**, with Reserved Font Name **Alef** |
| Bundled `python-bidi` 0.4.2 source | **LGPL-3.0-or-later** |
| Bundled `six` 1.17.0 source | MIT, with its own retained notice |
| Bundled official government PDF, text and logos | Separately attributed third-party material; **not relicensed by this project** |

The MIT license covers only this project's original work. It does not relicense
the font, `python-bidi`, `six`, the government form or externally installed
dependencies. Font bundling alongside MIT code is permitted by the OFL when
its conditions are met.

Keep the font's copyright notice and complete OFL license, and all other
applicable notices and source, when redistributing the repository or packaging
the skill. Do not sell the font by itself. Modified fonts must satisfy the OFL's
Reserved Font Name and licensing requirements. The library remains replaceable
and retains LGPL rights; do not strip its notices or impose restrictions
inconsistent with that license.

Read [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and the included complete
license texts before distributing or modifying these assets. These notices do
not grant permission to redistribute the government PDF.

## Repository layout

```text
Form 250 Assistant/
  settings.mcs.yml
  behaviors/fill-bl250/
    SKILL.md
    skill.mcs.yml
    assets/
      Alef-Regular.ttf
      Alef-OFL.txt
      DEPENDENCIES.txt
      bl250-original.pdf
      demo-data.json
      field-map.json
    scripts/
      fill_form.py
      vendor/
tests/
requirements-dev.txt
THIRD_PARTY_NOTICES.md
LICENSE
```

Generated `.mcs.yml` companions describe the skill and its payload files.
Local MSAGENT registrations, account/environment/deployment identifiers,
connection state, populated PDFs, archives and rendered previews are excluded
from Git. The unchanged blank `assets/bl250-original.pdf` is the sole PDF
exception. A clone is **authored source**, not a ready-to-use signed-in MSAGENT
project registration.

## Bundled template

The repository includes an unchanged blank copy of the BL/250 form provided
by the project owner, who confirmed authorization for public redistribution.
Source: [National Insurance Institute of Israel (Bituach Leumi), BL/250](https://www.btl.gov.il/טפסים%20ואישורים/Documents/t250.pdf).
This is not a claim that the form is public domain or available under MIT.
The form, explanatory text, logos and government marks remain subject to their
applicable rights and terms. Review the Institute's
[terms of use](https://www.btl.gov.il/About/Pages/תנאי%20שימוש.aspx)
and ensure your intended reuse or further distribution is permitted.

The current coordinate map was developed against a two-page, unrotated
612 x 792 point **July 2026** template with this SHA-256:

```text
8d227f8677907e2e210911c4155f283ccef688d083c68440867dd1fec85bccd5
```

The bundled template is located at:

```text
Form 250 Assistant/behaviors/fill-bl250/assets/bl250-original.pdf
```

The official download may change or differ from the tested file. The renderer
deliberately refuses a hash mismatch. If it differs, review the new form,
remap and verify every field, update the fingerprint, and repeat structural
and visual checks. **Do not just change the hash to bypass that safeguard.**
No PDF is fetched automatically, locally or at runtime.

## Run a synthetic example locally

Run these commands from the repository root:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python "Form 250 Assistant/behaviors/fill-bl250/scripts/fill_form.py" \
  --demo --output demo-bl250.pdf
.venv/bin/python -m unittest discover -s tests -v
```

Choose a new output filename for each run: existing files are never overwritten.
Real unsigned drafts use `--data /path/to/data.json` instead of `--demo`.
See `assets/demo-data.json` for the flat input shape and `assets/field-map.json`
for required fields and enum values. Keep identity, phone, withholding and
postcode values as strings. Dates are `YYYY-MM-DD`; times are `HH:MM`.
Never use the fictional fixture as real personal or accident information.

The checks cover the original second page, blank signature/receipt regions,
font embedding, mixed Hebrew/numeric bidi behavior, invalid inputs, overflow,
unsupported glyphs and protection against output overwrites. Local checks do
not establish live-agent or channel behavior.

## Use in Copilot Studio

Use a current **MSAGENT CLI** with CLI-authored Copilot Studio agent support.
Create a new CLI-agent project in your own tenant and environment. Add this
skill with its payload files using your supported skill import workflow;
preserve the font, dependency sources and license notices, and include the
template only when you have the appropriate rights.

Use the scaffolded project's actual schema identity and let its importer
generate matching component metadata. Do not copy another deployment's local
registration or assume this example's generated schema names identify an agent
in your environment. For local MSAGENT workspaces, keep CLI-managed `.config/`,
`.mcs/` and `agent.sync.yaml` out of source control.

Deploy as a development draft, inspect synchronization results for acceptance
of every resource (including the font and PDF), and publish only when ready.
Then test in a channel supporting generated-file delivery. A prompt such as
"Create a BL/250 example using fictional data and return the PDF" exercises the
demo flow. The provided instructions default to Hebrew and adapt to the user.

## Limitations and handling sensitive information

This example has been exercised with synthetic data; it is not a comprehensive
production, accessibility, security, multilingual or legal-compliance
evaluation. Unusual text, new form revisions, long values or runtime changes
may require adjustments. Unsupported glyphs and text overflow cause explicit
errors rather than silent replacement or truncation.

Real forms contain identity, employment and potentially health information.
Use appropriate organizational access controls, retention, privacy review and
human approval. Do not commit populated forms, personal inputs, logs containing
them, credentials or tenant-specific connection state. A `.gitignore` is only
a safeguard, not a substitute for reviewing every staged change.

This example is not affiliated with or endorsed by the National Insurance
Institute or the font/library authors. Microsoft product names identify the
platform used and do not imply endorsement.

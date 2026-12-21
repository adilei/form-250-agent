# Third-party licenses and redistribution

The root [MIT license](LICENSE) applies to original project code, documentation,
field-map data and synthetic fixtures. It does **not** replace the licenses or
copyright notices for third-party material. Distributing this repository or a
skill bundle requires complying with each applicable license.

All paths below are relative to
`Form 250 Assistant/behaviors/fill-bl250/`.

## Alef Regular: SIL Open Font License 1.1

- File: `assets/Alef-Regular.ttf`, distributed unmodified.
- Copyright (c) 2012, HaGilda & Mushon Zer-Aviv.
- Reserved Font Name: **Alef**.
- Upstream: <https://github.com/google/fonts/tree/main/ofl/alef>.
- Complete copyright notice and license: [`assets/Alef-OFL.txt`](Form%20250%20Assistant/behaviors/fill-bl250/assets/Alef-OFL.txt).

The font remains under **SIL OFL 1.1**, not MIT. Retain the copyright notice
and complete OFL text with redistributed copies, including copies inside a
skill bundle. The font cannot be sold by itself. A modified font must comply
with the Reserved Font Name restrictions and remain under the OFL. Do not
claim endorsement by the font authors.

The OFL permits bundling with software under other licenses. Documents produced
using the font are not required to adopt the OFL merely because they use it.
See the [OFL usage guidance](https://openfontlicense.org/how-to-use-ofl-fonts/).

## python-bidi 0.4.2: LGPL-3.0-or-later

- Files: unmodified `scripts/vendor/bidi/__init__.py`, `algorithm.py` and
  `mirror.py`.
- Copyright (C) 2008-2010 Yaacov Zamir.
- Copyright (C) 2010-2015 Meir Kriheli.
- Upstream: <https://pypi.org/project/python-bidi/0.4.2/>.
- Full license texts:
  [`python-bidi-COPYING.LESSER.txt`](Form%20250%20Assistant/behaviors/fill-bl250/scripts/vendor/python-bidi-COPYING.LESSER.txt)
  and
  [`python-bidi-COPYING.txt`](Form%20250%20Assistant/behaviors/fill-bl250/scripts/vendor/python-bidi-COPYING.txt).

This library remains under **LGPL-3.0-or-later**, not MIT. Its complete Python
module sources used by the application are included in readable, replaceable
form, with their original notices intact. The renderer imports the library
through its module interface; it does not incorporate its implementation into
the MIT-licensed renderer.

Recipients may replace or modify the library and reverse-engineer the combined
work for debugging those modifications as allowed by the LGPL. This project
imposes no additional restriction on those rights. Preserve the LGPL/GPL texts
and applicable source notices when redistributing the library, including in
skill archives. If you change or redistribute a combined work, comply with the
LGPL's applicable source, modification and recombination requirements; the
root MIT license does not remove them.

## six 1.17.0: MIT

- File: unmodified `scripts/vendor/six.py`.
- Copyright (c) 2010-2024 Benjamin Peterson.
- Upstream: <https://pypi.org/project/six/1.17.0/>.
- License: [`six-LICENSE.txt`](Form%20250%20Assistant/behaviors/fill-bl250/scripts/vendor/six-LICENSE.txt).

Retain this upstream copyright and license in redistributed copies.

## External Python dependencies

`pypdf`, `reportlab` and the test-only `pypdfium2` are installed separately, not
vendored in this repository. Their own distribution licenses and notices apply.
The development requirements do not grant additional rights over those
packages or their dependencies.

## Government form: included unchanged, not relicensed

The official BL/250 PDF, its explanatory text, logos and government marks are
**not** covered by the project's MIT license. An unchanged blank copy is
included at `assets/bl250-original.pdf`, supplied by the project owner, who
confirmed authorization for public redistribution. The repository does not
claim ownership of the form, public-domain status, or a new open-source license
for it. Its applicable third-party rights remain intact.

Source:
<https://www.btl.gov.il/טפסים%20ואישורים/Documents/t250.pdf>.

The National Insurance Institute's
[terms of use](https://www.btl.gov.il/About/Pages/תנאי%20שימוש.aspx)
assert copyright in its publications and restrict redistribution of protected
material without prior written permission, subject to applicable copyright law.
These general terms do not establish whether this specific blank form, or every
element of it, is copyright-protected. Inclusion here does not replace those
terms or grant a blanket permission for every subsequent use or redistribution.
Obtain any rights needed for your intended use and distribution. Inclusion of
a locally acquired PDF in a deployment, archive or generated document does not
make it MIT-licensed or establish permission to redistribute it.

This project is not affiliated with or endorsed by the National Insurance
Institute or the font and library authors.

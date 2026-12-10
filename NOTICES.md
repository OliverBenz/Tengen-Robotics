# Notices

Which license covers which part of Tengen-Robotics. The license texts are in `LICENSES/`; the license of every file is
listed in `REUSE.toml`.

Source: <https://github.com/OliverBenz/Tengen-Robotics>. The tag of a release holds the design of exactly that release.

| Part | License | Copyright | License text |
|---|---|---|---|
| Hardware design: CAD models, STEP/STL/3MF exports, renders, build guides, manuals, design documents, parts data | CERN-OHL-S-2.0 | 2026 Oliver Benz | `CERN-OHL-S-2.0.txt` |
| Software: CAD build scripts, calculations, document generators, tests, tools, firmware (`*.py`, `*.sh`, `*.rs`, `*.c`, `*.cpp`, `*.h`, `*.hpp` and other source files; everything in a `firmware/` or `software/` folder) | AGPL-3.0-only | 2026 Oliver Benz | `AGPL-3.0-only.txt` |

## No warranty, no liability

Tengen-Robotics is work in progress (see the current state in [arm/README.md](arm/README.md#current-state)). It is
provided as is, without warranty of any kind. The authors are not liable for any cost, damage or injury that results
from using it, including parts bought, materials used and machines built from it. The binding terms are section 6
("Disclaimer and Liability") of CERN-OHL-S-2.0 for the hardware design and sections 15 and 16 of AGPL-3.0 for the
software.

## Bought parts and fonts

Bought parts (motors, bearings, belts, screws, electronics) are "Available Components" in the sense of CERN-OHL-S-2.0:
their own designs are not covered and do not have to be published.

The HTML build guides link the IBM Plex and Space Grotesk fonts from Google Fonts (SIL Open Font License 1.1); no font
files are shipped. Without a network connection the guides fall back to system fonts.

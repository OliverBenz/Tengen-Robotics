# Tengen-Robotics

Open hardware for [Tengen](https://github.com/OliverBenz/Tengen-Go) (天元): robots that play Go on a real board.
Tengen-Go is the software (game logic, networking, board detection, the client); this repository holds the machines.

<p align="center">
  <img src="./arm/docs/img/sente_hero.png" alt="CAD render of the whole Sente system: the arm on its green base reaches over a 19 by 19 Go board with a game in progress and holds a black stone over its next point; stone trays and prisoner bins stand on both sides of the base" width="800">
  <br>
  <em>Sente placing a stone: the full CAD model with every screw, on a 424 × 460 mm board, with the stone trays and
  prisoner bins beside the base (the trays are still placeholder boxes). <a href="arm/README.md#views">More views</a>.</em>
</p>

| Project | What it is | Status |
|---|---|---|
| [`arm/`](arm/README.md) | **Sente**, a 3D-printed SCARA arm that picks Go stones from trays and places them on a 19 × 19 board, opposite a human player | v1.0, under construction: modules 1–5 designed and printable; electronics wiring, firmware and stone trays missing; real-world testing under way |

Everything here is work in progress and provided as is, without warranty: use it at your own risk. The authors take no
responsibility for costs or damage resulting from it ([details](arm/README.md#current-state)).

## License

Hardware design (CAD, exports, renders, documentation): [CERN-OHL-S-2.0](LICENSES/CERN-OHL-S-2.0.txt).
Software (CAD build scripts, calculations, generators, tests, firmware): [AGPL-3.0-only](LICENSES/AGPL-3.0-only.txt).
The same texts are at the top level as [LICENSE](LICENSE) and [LICENSE-AGPL](LICENSE-AGPL).
Details in [NOTICES.md](NOTICES.md); every file's license is listed in [REUSE.toml](REUSE.toml).

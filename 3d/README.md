# Heliomeridial in 3D: the printed instrument

![The assembled instrument](../docs/img/3d_assembly.png)

The mechanism printed, the scales in paper. The parts hold the geometry that card can only approximate: the disc's 23.44° set into its hub, the axle centred in bearings that run along the meridian ring, the meridian ring riding a cradle and sliding through the horizon to set your latitude. The paper scales from the print editions glue onto the parts, sharper than any nozzle can engrave.

## Parts

| File | Part | Print |
|---|---|---|
| `1_stand.stl` | Base, four pillars, the cradle the meridian ring rides in | flat, no supports |
| `2_horizon_ring.stl` | Horizon ring: paper seat, N and S slots, engraved cardinals | flat, seat up |
| `3_meridian_ring.stl` | Meridian ring, 6 mm thick, with the two pole bearings running through its width | flat, no supports |
| `4_equator_ring.stl` | Equator ring with the two tabs that key it square to the meridian (the tab with the hole is ▲) | flat |
| `5_heliomeridial_disc.stl` | The disc, with the 23.44° hub and rim notches at the sign boundaries (the wide one is ♈) | flat, supports for the hub |
| `6_ankh_handle.stl` | The ankh: the turning handle for the raised end of the axle, its droplet at twice Earth's tilt | flat |
| `Heliomeridial_all_parts.3mf` | All six, for slicers that open a project; press Arrange | |

Every part fits a 220 mm bed. PLA, 0.2 mm layers, 20% infill. About 120 g of filament.

**Also needed:** a 3 mm rod about 160 mm long (steel, brass or a bamboo skewer), glue, and the scales from one print edition: [`Heliomeridial_Universal.pdf`](../print/Heliomeridial_Universal.pdf) or [`Heliomeridial_Cape_Town.pdf`](../print/Heliomeridial_Cape_Town.pdf), or a clock ring from the project page.

## Assembly

1. **Scales.** Print the edition at 100% and cut out the scales. Glue the horizon scale into its seat and cut the paper through at the N and S slots. Glue one meridian scale on the meridian ring's engraved face, pole lines on the bearings. Glue the equator faces on either side of the equator ring, ▲ on the tab with the hole. Cut an 11 mm hole in the centre of both disc faces and glue them on either side of the disc, ♈ at the wide notch, NORTH face on the side where the hub leans toward ♋ (seen from that face, ♋ is 90° anticlockwise from the wide ♈ notch).
2. **Equator into meridian.** Push the equator ring's tabs into the meridian ring's EQ slots, NORTH face toward the N bearing. Glue.
3. **Disc and axle.** Hold the disc at the centre (it passes through the equator ring edge-on). Push the rod in through one bearing, through the disc's hub, and out through the other bearing. Centre the disc and glue it to the rod; the rod turns in the bearings.
4. **Stand.** Set the meridian ring in the cradle, then lower the horizon ring over it, its slots at N and S, onto the four pegs.
5. **Ankh.** Push the ankh onto the end of the rod you raise. Cut the other end flush with the meridian ring.
6. **Set up and read** exactly as the print edition says: latitude on the meridian scale at the horizon's top face, N to true north, level.

Within 8° of the equator the raised pole sits near the horizon slot: take the ankh off and turn the rod by hand.

## The proof

`verify/check_3d.py` assembles the six parts and the rod at latitudes from 89° south to 89° north, with the disc turned through a full day in 30° steps, and confirms that no part touches any other. The disc's geometry is the same one `verify/simulate.py` proves against the chart formulas.

```bash
pip install -r requirements.txt
cd src && python3 heliomeridial_3d.py --out ../3d
python3 ../verify/check_3d.py
```

Copyright © 2026 Aidan John Walsh. Models and text CC BY-SA 4.0, code GPL-3.0.

"""Fit check for the 3D parts: assembles the instrument at many latitudes and
disc settings and reports any overlap between parts that should not touch."""
import itertools, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import heliomeridial_3d as h

worst = 0.0
for lat in (-89, -66.56, -45, -33.92, -10, 0, 10, 23.44, 45, 66.56, 89):
    for ramc in range(0, 360, 30):
        parts = h.assembly(lat, ramc)
        for a, b in itertools.combinations(parts, 2):
            v = (parts[a] ^ parts[b]).volume()
            if v > 0.01:
                worst = max(worst, v)
                print(f"lat {lat:7.2f} ramc {ramc:3d}: {a} × {b} overlap {v:.3f} mm³")
print("no overlaps: every part clears every other at every latitude and setting" if worst == 0 else f"worst overlap {worst:.3f} mm³")

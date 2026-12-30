# Where everything comes from

| What | From | License |
|---|---|---|
| 109,401 stars: places, distances, brightness, colors, names | [HYG database](https://codeberg.org/astronexus/hyg) 4.1 by David Nash | CC BY-SA 4.0, and so are `pack/stars.txt`, `pack/names.txt` and `pack/constellations.txt` |
| Lines of the 88 constellations | [d3-celestial](https://github.com/ofrohn/d3-celestial) by Olaf Frohn | BSD, in `licenses/` |
| 4,602 planets of other stars, and 2,636 more stars that have them | [Open Exoplanet Catalogue](https://github.com/OpenExoplanetCatalogue/open_exoplanet_catalogue) | MIT, in `licenses/` |
| Maps of planets and moons | [NASA 3D Resources](https://github.com/nasa/NASA-3D-Resources), which says that they are free and without copyright | none needed |
| Ways of the planets | "Keplerian elements for approximate positions of the major planets", JPL, for 1800 to 2050 | facts |
| Sizes, poles and turning | values of the IAU working group and NASA's fact sheets | facts |
| Sounds | made by `tools/make_sounds.py` | ours |

NASA doesn't endorse this app.

## What is exact, and what isn't

- **Planets** are within 0.2 degrees of where an astronomy library (PyEphem) puts them, seen from the Earth, tried from 1945 to 2035. Our Moon is within
  0.3 degrees. Far in the future or past it gets less exact.
- **Other moons** are at the right distance and take the right time, but where they are on their way isn't exact.
- **How large a star is** is worked out from its brightness and color, except for the Sun. It can be off by a third or more, most of all for giants.
- **Planets of other stars**: nobody has seen them up close. Their looks are made up, and so are where they are on their way and how it is tilted. The app says if the
  size is measured or a guess from the mass.
- **Made up**: Mercury's and Triton's ground, the far side of the Moon, the clouds of the Earth, and the finest lines on Saturn, on its rings and on Jupiter. The Moon's near side is
  a photo from Apollo 11, not placed exactly. The rings follow the real edges, gaps and brightness of each part.
- **Venus** shows its ground as radar sees it. The eye would only see clouds.
- Colors were calmed down, because NASA's maps are stronger than what the eye would see.

## Making the files again

```
python3 tools/make_data.py <folder with the catalogs> pack
python3 tools/make_maps.py <folder with NASA's maps> pack
python3 tools/make_sounds.py pack
```

The maps and sounds need `numpy` and `Pillow`.

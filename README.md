# Stellar Chart (v0.1.0)

Real stars and worlds to fly through, on a phone and a PC. Made in [Perigree](https://github.com/courier-iot/Perigree).
It draws everything with the processor, without a graphics card, and works without the internet.

- 109,401 real stars where they really are, the 88 constellations, and 4,602 planets of other stars
- The Sun, 8 planets, Pluto and 13 moons at their true size and distance, where they are right now
- **Loop**: fly around a world close to its ground. Saturn is the one to begin with. **Earth** puts ours beside it, to show the scale
- **Fly there** takes a few seconds. With **Honest speeds** you never beat light: choose Voyager's speed or up to 99% of light, and let
  the time run faster if you like
- A glass cockpit that you can turn off, real colors or crimson, and sound or silence

## Flying

| | Phone | PC |
|---|---|---|
| Look around | drag | drag |
| Fly | push the stick on the right up or down | W and S, or the stick. A and D go sideways, Q and E roll |
| Closer or farther | | mouse wheel |
| Choose something | tap it | click it. F searches |
| Fly there, loop, stop | the buttons | G, L, space |
| How fast it draws | | F3 |

The farther everything is, the faster you fly.

What is real and what is made up is in [DATA.md](DATA.md).

## Build it

GitHub Actions builds it and releases it when `version.txt` has a new version. It needs your signing key as the secrets
`SIGNING_KEYSTORE_BASE64`, `SIGNING_STORE_PASSWORD`, `SIGNING_KEY_ALIAS` and `SIGNING_KEY_PASSWORD`. *Apply signing key* in Stellar
AutoHub fills them in.

The code is under the MIT license. The data has licenses of its own, see [DATA.md](DATA.md).

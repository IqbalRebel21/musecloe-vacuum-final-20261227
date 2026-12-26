# Wordless Standoff: Robot Vacuum vs. One Stubborn Sock

[![make.fun bounty](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)
[![rank](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/IqbalRebel21/musecloe-vacuum-final-20261227/rank.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)
[![reward](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/IqbalRebel21/musecloe-vacuum-final-20261227/reward.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)

A single wordless visual-comedy picture, drawn entirely by code: a round
robot vacuum and one lone stubborn sock, both in cowboy hats, locked in a
western high-noon standoff on a living-room rug. The vacuum's side brush
hovers like a gunslinger's hand over its holster, the sock stands with
hands on hips and toe tapping, and a dust-bunny tumbleweed rolls between
them under the noon sun. No text, no captions — the joke is all staging.

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` (1024×1024). Python standard library only —
the image is rasterised by hand with supersampled spans and encoded as a
PNG with `zlib`/`struct`, so it runs offline with no dependencies. Set
`MAKEFUN_OUTPUT_DIR` to write `entry.png` somewhere else.

## License

MIT — see [LICENSE](LICENSE).

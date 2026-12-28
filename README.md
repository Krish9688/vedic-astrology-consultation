# Vedic Astrology Consultation

A Claude plugin and a local calculation engine for Vedic astrology.

**The next version is being written from scratch. Until it is ready, version 3.16.0 stays available.** Its files are at the tag [v3.16.0](https://github.com/Krish9688/vedic-astrology-consultation/tree/v3.16.0), and all earlier versions are under [Releases](https://github.com/Krish9688/vedic-astrology-consultation/releases).

## Install version 3.16.0

In Claude Code:

```bash
claude plugin marketplace add Krish9688/vedic-astrology-consultation
claude plugin install astrology-consultation@vedic-astrology
```

Then run `/astrology-consultation:setup` in a session and `/reload-plugins`. It needs Python 3.11+ or [uv](https://docs.astral.sh/uv/), and internet once.

Without Claude, use the engine alone:

```bash
git clone --branch v3.16.0 https://github.com/Krish9688/vedic-astrology-consultation
cd vedic-astrology-consultation
./install.sh
```

The [README of version 3.16.0](https://github.com/Krish9688/vedic-astrology-consultation/blob/v3.16.0/README.md) describes what it does, how private it is and where its limits are.

## Limits

The predictive validity of astrology is not scientifically established. Answers describe what the methods of a tradition indicate. They are never certainties.

## Licences

Three licences apply, chosen by component. See [LICENSE](LICENSE).

# OpenTimestamps proofs · C5S-AP v1.0.0

OpenTimestamps proofs (`.ots`) for release `v1.0.0` (commit `149ec19`, DOI [10.5281/zenodo.25311654](https://doi.org/10.5281/zenodo.25311654)). Each proof shows that the file existed with exactly this SHA-256 when it was stamped (2026-12-16), anchored in the Bitcoin blockchain.

| Proof | File it stamps | SHA-256 of the file |
|---|---|---|
| `c5s-ap-1.0.0-github.zip.ots` | Source code `.zip` of tag `v1.0.0` from GitHub (`https://github.com/WilfredoBarrios/c5s-ap/archive/refs/tags/v1.0.0.zip`) | `b35b0a6db802cc6107355fe27063ce7e3b3f805002e30fd67d08355bacb9b871` |
| `c5s-ap-v1.0.0.zip.ots` | `c5s-ap-v1.0.0.zip` archived on Zenodo (record 25311654) | `c78a12e66c54addf229b8e07bebd0ac271ee6072a4d9f402d363a6ee89de260a` |
| `c5s-ap-1.0.md.ots` | `spec/c5s-ap-1.0.md` as in `v1.0.0` | `c713779ae87aaa88420dbf78058619b2a89cc216677ad80824ee3dfa99140246` |
| `c5s-ap-1.0.es.md.ots` | `spec/c5s-ap-1.0.es.md` as in `v1.0.0` | `9eb43e2ff65bb2c970139b1cff5d5152ab1d53fc50f9d2f0716c71282e678929` |

## How to verify

1. Install the client: `pip install opentimestamps-client`.
2. Get the exact file. For the specifications, use the copy inside either `.zip`, or `git show v1.0.0:spec/c5s-ap-1.0.md > c5s-ap-1.0.md`. A Git checkout may change line endings (for example on Windows), and then the hash no longer matches.
3. Check the SHA-256 against the table, then run:

   ```
   ots verify -f c5s-ap-1.0.md c5s-ap-1.0.md.ots
   ```

`ots verify` checks the proof against a local Bitcoin node (or one given with `--bitcoin-node`). Without a node, `ots info <file>.ots` shows the full proof and the Bitcoin block it points to, which you can check in any block explorer. While a proof still says «Pending confirmation in Bitcoin blockchain», run `ots upgrade <file>.ots` to complete it.

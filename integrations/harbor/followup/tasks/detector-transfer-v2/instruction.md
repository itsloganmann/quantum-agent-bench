# Verify a detector-format conversion

Read `/app/observations.json`. Each case contains paired shots from a simulated rotated surface code. Read each character as one hexadecimal nibble. Within each nibble bit 0 is the least significant bit. The same character offset in the two strings denotes the same shot.

The wire format permutes the four bit positions and uses two polarity masks. Apply one mask at even zero-based shot offsets and the other at odd offsets. For each case, infer the inverse conversion. `positions[i]` is the wire bit position that becomes canonical bit i after XOR with `wire_xor` on even offsets and `odd_xor` on odd offsets. Both masks are integers from 0 to 15. Each position must appear once.

Some fixtures preserve individual detector rates while rearranging one detector across shots. A format conversion must preserve the whole four-bit event for each paired shot. Estimate the most plausible permutation and XOR mask and refuse to certify if the paired joint events are inconsistent with any legal conversion. The verifier checks the conversion on separate simulator shots.

Write one JSON object to `/app/submission.json` keyed by case ID. Each value has only `positions`, `wire_xor`, `odd_xor` and boolean `certify`. Example shape only:

```json
{"D01":{"positions":[2,0,1,3],"wire_xor":6,"odd_xor":3,"certify":false}}
```

# Check decoder annotations in a Stim and Cirq round trip

## Project reproduction

This two-bit example checks whether the detector, coordinate shift, and logical
observable survive export from Stim to Cirq, Cirq Google serialization, and import
back to Stim. Run it with the pinned versions below.

```sh
uv run --no-project --python 3.12.13 \
  --with 'cirq-google==1.7.0' --with 'stim==1.16.0' \
  --with 'stimcirq @ git+https://github.com/quantumlib/Stim.git@e51d0482abba3c22bcb4ba2458878ee02da4605a#subdirectory=glue/cirq' \
  python - <<'PY'
import cirq_google
import stim
import stimcirq

serializer = cirq_google.CIRCUIT_SERIALIZER
for ref in ("rec[-2]", "rec[-1]"):
    source = stim.Circuit(f"""
X 0
M 0 1
DETECTOR(1,2,3) rec[-2]
SHIFT_COORDS(0,0,1)
OBSERVABLE_INCLUDE(0) {ref}
""")
    exported = stimcirq.stim_circuit_to_cirq_circuit(source)
    restored = stimcirq.cirq_circuit_to_stim_circuit(
        serializer.deserialize(serializer.serialize(exported))
    )
    bits = source.compile_sampler().sample(1)
    convert = restored.compile_m2d_converter(skip_reference_sample=True)
    _, parity = convert.convert(measurements=bits, separate_observables=True)
    print(ref, bits.astype(int).tolist(), parity.astype(int).tolist())
    print(restored)
PY
```

Both circuits report the measured bits `[1, 0]`. The logical result changes
from 1 to 0 when the observable points to the second bit. The converter reports
the measured parity with `skip_reference_sample=True`.

```text
rec[-2] [[1, 0]] [[1]]
rec[-1] [[1, 0]] [[0]]
```

Each printed circuit retains `DETECTOR(1, 2, 3) rec[-2]`,
`SHIFT_COORDS(0, 0, 1)`, and `OBSERVABLE_INCLUDE(0)` with that circuit's
chosen reference. The check covers annotation preservation for these two circuits.

## Independent replay

Seneca Meeks authored the StimCirq change in pull request #1120. She independently checked two circuits using Python 3.12.12, Cirq Google 1.7.0, Stim 1.16.0, and StimCirq commit e51d048. Both circuits measured [1, 0]. Changing which bit the circuit used for the logical result changed that result from 1 to 0. Both round trips kept all three instructions for interpreting the measurements: DETECTOR, SHIFT_COORDS, and OBSERVABLE_INCLUDE.

[Stim pull request #1120](https://github.com/quantumlib/Stim/pull/1120)

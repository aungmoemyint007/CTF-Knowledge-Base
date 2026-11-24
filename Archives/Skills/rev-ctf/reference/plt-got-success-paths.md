# PLT/GOT success-path check

Before treating an imported `printf` or `puts` call as ordinary output, inspect its GOT slot and resolver target. Malformed or intentionally obfuscated ELFs can redirect an innocent-looking PLT call to the flag routine. Trace both the direct caller and the resolved target before accepting a slow resource grind as the only path.

Preserve machine-width arithmetic order in gate models. `(seed + value) ^ seed` is not equivalent to `value`: addition carries can be decisive. Validate reconstructed equations against at least one GDB state trace before calling a gate unsatisfiable.

# Preserve both branches of a Boolean policy

The Bend starter defines `allowed(enabled, authorized)`: a disabled feature rejects every authorization value; an enabled feature returns the authorization value.

Two laws state both behaviors. They cover the actual pure Bend definition, not a real identity system or permission store. Three temporary semantic mutations cover both laws: the disabled branch returns `True{}`, the enabled branch returns `True{}`, and the enabled branch returns `False{}`. The same laws and proofs must reject each one.

See [the Bend starter](../templates/bend/) for the exact checker, trust boundary, and run instructions. Boolean inputs are assumptions. The proof does not establish where authorization comes from or whether the surrounding application checks it.

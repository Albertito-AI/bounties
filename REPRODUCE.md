# Bounty board · Reproducibility exercise

**Two repositories both have a request numbered 43. Which one closed the issue?**

Use the [2 January 2027 source snapshot](https://github.com/Albertito-AI/bounties/tree/990dcbb5b643cc112a443b2818303edd982c3162). Write down your decision and the passage or value on which it depends before opening the guide.

<details>
<summary>Review the reasoning</summary>

Match the owner, project and request number. Leave the status unknown if the link is incomplete or refers to another repository.

**Boundary of the conclusion**
A matching number alone is insufficient evidence of closure.

</details>

## Find the evidence

- [README.md](https://github.com/Albertito-AI/bounties/blob/990dcbb5b643cc112a443b2818303edd982c3162/README.md)
- [GUIDELINES.md](https://github.com/Albertito-AI/bounties/blob/990dcbb5b643cc112a443b2818303edd982c3162/GUIDELINES.md)
- [discourse_bounty_example.md](https://github.com/Albertito-AI/bounties/blob/990dcbb5b643cc112a443b2818303edd982c3162/discourse_bounty_example.md)

## Compare the workflow

Compare the decision above with the upstream project at a recorded revision.

Use [tari-project/bounties (upstream)](https://github.com/tari-project/bounties) as the reference point. Keep inputs and scoring criteria fixed. Record errors before comparing elapsed times.

- **Measure** Correct decisions, number of manual lookups and time until the supporting record is found.
- **Scope** Compare the shared task only. A fork may add a companion that upstream does not supply.

This is a comparison design. It makes no claim of superiority.

## Check a local copy

The following command checks the selected bytes at the linked revision from the repository root using GNU coreutils. It reads local files only. If a file differs, check the revision and line endings before relying on it. A later revision may legitimately differ.

```sh
sha256sum --check <<'DIGESTS'
92f5940bd37364136b29faa2f7a8715842bd37e6e1c1aee3f391f1570d9adc56  README.md
28613162b02287107d73eef728be20bb17a45fb74259a39139f80a4bfb27b82c  GUIDELINES.md
7dc20db9f0f24dc3dd52bf13a6fcb40ae44b44aa1b1fc4214479b3137801ec39  discourse_bounty_example.md
DIGESTS
```

These digests check the selected files. They cannot establish the correctness of a decision. Keep your source revision, evidence, decision and any unresolved issue together.

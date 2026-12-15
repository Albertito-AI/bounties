# When matching labels conceal a mismatch

**A ten-minute exercise in reviewing a fictional bounty draft.** This lesson covers contributions to the Albertito-AI fork. Read the files in your browser. No issue, account, payout or live board update is involved.

## Check the draft against its assumptions

The [local assistant example](atlas_assist/README.md) starts with tier S, declares a wallet risk and proposes tier S. Its labels are `bounty` and `bounty-S`. Its listed amount of 15,000 XTM agrees with the S entry in the [fork's checking code](atlas_assist/domain.py).

Why might the draft still need work? The amount and labels are checked against the **draft** tier. A separate check starts from the **base** tier and raises it once if any risk area is supplied. In this example that points to M. The assistant also flags “Add tests if feasible” because a reviewer needs an observable outcome.

## Try two changes on paper

1. Add signing as a second risk area, retaining the other inputs. Does the suggested tier change again?
2. Change the proposed tier to M, keeping both risk areas and the old labels and amount. Which concerns remain? Replace the vague test criterion with one a reviewer could check.

<details>
<summary>Compare your review</summary>

The suggestion remains M. The [regression cases](atlas_assist/check_domain.py) exercise both risks together. After the proposed change to M, the size label and amount require reconciliation. The local table associates M with 60,000 XTM. Risk review remains necessary. A testable criterion could read “The two-risk fixture returns M and flags criterion 3.” A maintainer decides the final scope and tier. These are fixture values, with no payment commitment.

</details>

## A second trap in the board record

Two fictional repositories each have a pull request numbered 43. Only the first is known to have merged. Can a board mark both as merged?

The answer is no. Read the supplied repository name together with the number. Compare the [board generator](scripts/generate_readme.py) with [the fork's proposed regression tests in pull request 7](https://github.com/Albertito-AI/bounties/pull/7). The proposal keeps a valid cross-repository link visible with an unknown state. Treat that behaviour as a proposal pending integration. A shared number alone supplies no evidence about the second request.

The [fork boundaries](AGENTS.md) distinguish local review from upstream operations. Leave the board and issue records unchanged during this exercise.

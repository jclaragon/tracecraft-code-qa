# SIC task amounts

**Proposal sample for [W1-1](https://github.com/siccfo/sic-escrow/issues/24)** · Base, 12 December 2026, 23:05:11 UTC

Task 2 held zero USDC when we checked it. Its original posted amount was 5 USDC. The three buttons in the [standalone example](index.html) let you compare the recorded data with two simulated failures. Download that single HTML file and open it locally. No wallet or setup is needed.

![With the receipt for task 3 in place of task 2, the row retains its zero balance but withholds the original amount and link.](mismatch.png)

## Why a separate check matters

Tasks 2 and 3 had the same posted amount. Checking the number alone would let the wrong receipt pass. The example compares the contract, event signature, task ID, poster, deadline, specification hash and fee snapshot. A missing or inconsistent receipt leaves the original offer unknown. The balance comes directly from the saved task.

## Reproduce the comparison

Run `node --test amounts.test.cjs` in this directory using Node 22 or newer. The 14 offline tests cover the four recorded tasks, exact USDC precision, malformed inputs and missing or unrelated receipts. The browser copy embeds the same [decoder](amounts.js) and [recorded reads](sample.json). The explorer links open an external site only when followed.

For an independent check, compare [Base block 69,631,678](https://basescan.org/block/69631678) with the block hash in the sample. Read `getTask(uint256)` for IDs 1 through 4 at that block on [the contract](https://basescan.org/address/0x6a156bb17046cb941b79ac7691b242163f98a472). Compare the stored event fields with the corresponding TaskPosted logs from the four linked transactions. The Base and PublicNode endpoints returned identical task bytes and selected log fields in this check.

This limited preview illustrates one display decision using recorded data. Live discovery, filters and RPC failover belong to the proposed board. A comparison of two RPC sources cannot establish independent proof of transaction inclusion. The displayed amounts are historical offers and balances. They do not measure take-home earnings.

Prepared with OpenAI Codex. MIT license.

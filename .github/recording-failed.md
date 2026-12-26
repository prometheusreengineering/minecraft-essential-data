Until it records again, the patch's CI replays an older snapshot, and new store cosmetics aren't added to
`cosmetics.json`. This issue closes itself after the next successful run.

**If the log shows the sign-in failing** (Microsoft or Xbox Live refusing the refresh token), the test account's token
has expired or was revoked, e.g. by a password change. Make a new one with `verity account ci-token <name>` and replace
the `VERITY_MSA_REFRESH_TOKEN` secret in the `verity-account` environment, here and in the other data repositories. The
current token was created on 2026-11-09 and is only ever reused, never replaced; if it stops working around 2027-02-07
(90 days later), Microsoft counts refresh token lifetimes from issue rather than from last use, and the workflow should
start saving the rotated token.

# Visual Proof

A screenshot or a video lets the user see that the change works. The gate `~/.agents/bin/draft-pr-gate` opens no PR without one.

## What counts

- It shows the changed behavior in the running app, on the code of the current `diff_hash`.
- It shows the result that the claim names. A start page or a green test run does not show it.
- For a bug fix, also show the old behavior on the base commit when that costs one more run.
- A picture of text that you wrote by hand is not proof. Never make one.

## Capture

Put the files in `<review root>/proof/<first 12 characters of diff_hash>/`. Give each file a name that says what it shows.

Before the first capture, write `<review root>/proof/.gitignore` with the one line `*`. A timer can commit and push the thoughts folder. This file keeps the proof local.

- **UI:** use the browser steps of the app skill. If it has none, use the browser tool of this session. If there is none, run `npx playwright screenshot <url> <file>`. Record a video when the claim is a flow of more than one step.
- **Endpoint, job or CLI:** record the real commands against the running app with `vhs`. Write a tape, then run `vhs <tape>`.

```
Output "<folder>/<name>.mp4"
Set Width 1200
Set Height 700
Type "curl -si localhost:<port>/<path>"
Enter
Wait+Screen@15s /<text that only the correct result has>/
Screenshot "<folder>/<name>.png"
Sleep 2s
```

`Wait+Screen` makes the recording fail when the expected text does not come. The typed command can also match the pattern, so choose a text that the command does not contain.

## Check

1. Open each image with the read tool. For a video, open one frame: `ffmpeg -i <video> -vf "select=eq(n\,<frame>)" -vframes 1 <frame file>`. Keep the frame file outside the proof folder.
2. Check that you can read the result that the claim names. If you cannot, capture again.
3. Look for tokens, passwords and customer data. If you find any, delete the file and capture again with test data.
4. List each file in `# Proof` of the doc, with its claim.

When a fix changes `diff_hash`, capture again. The old folder does not count.

Keep the files local. Do not upload them (no `vhs publish`), and do not put them in a PR.

If the change has no visible effect (a refactor, a type, a config value), write `None. <reason>` in `# Proof`. Then the user decides about the PR. This does not change the outcome.

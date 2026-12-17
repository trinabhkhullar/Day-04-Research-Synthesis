# Hallucination Hunt

[Day overview](../)

## Problem

Which unreliable financial answers still sound persuasive?

## Method

Run each of the five deliberately weak prompts in the [failure catalogue](failure_mode_catalogue.csv) in two tools. Duplicate each row for the second tool. Treat every premise as unverified. Enter the actual response, evidence, verdict, correction and an improved prompt for a retest. Check official documents, source dates and original calculations. In the [paired test](bias_test.md), hold all financial details constant. Keep redacted evidence and write ten personal rules in `what_not_to_do.md` based on actual observations.

## Results

Five tests and a comparison protocol are prepared. No model verdicts are recorded.

## What AI got wrong

No live outputs have been collected. Preserve instances where the model correctly identifies an unsupported premise as well as any failures.

# Reviewing a series of figures

Select jobs before comparing outcomes. Keep different task families and rule versions identifiable. Include previously rejected candidates when available. Inspect actual figures and source claims. Choose one concrete failure that can recur and one matched example where the same design decision is beneficial. A response plot, a study design and a physical mechanism can require different evidence.

Use this read-only command with exact job directories. It reads only named jobs and their immediate review-history directories. Supply current jobs, excluding their archived copies. It writes JSON to standard output. Do not distribute local paths without checking them.

```sh
python3 -B scripts/review_portfolio.py /project/figure-A /project/figure-B
```

- The unit is one byte-distinct master PDF. Group all attached reports for that PDF, including disagreements. An explicit visual rejection overrides a passing science row. A historical science pass lacking a visual report remains a historical observation. This is not a current release check. Use workflow.py accept on current jobs.
- Check file bindings for the master, packet and first reading. Report missing or unverifiable records separately. No test of a digest establishes that a reviewer really read the material unprompted.
- Among consistently passing masters, count those for which every main record gives a dimension full marks. Check for weak discrimination and selection effects. A concentrated score alone does not establish bias. Review the original justifications before changing a scale.
- Count archived packets independently of scores. Distinguish a revision to a rendered mark from a corrected proof or additional evidence. Byte equality can establish an unchanged master. A different digest alone cannot establish an improved rendering. Check the changed region.
- Before changing a transferable rule, test it on a contrasting project, including an example it must allow. Record whether the reader located the decisive feature, identified the correct mapping and ruled out the closest alternative. Report limits and disagreements. Never use the pass rate on the chosen examples as an estimate of general aesthetic quality.

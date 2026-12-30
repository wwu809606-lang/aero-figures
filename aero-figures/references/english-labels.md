# English labels in scientific figures

First [recover the relation from the project](project-first.md#from-source-to-scientific-english). Follow the vocabulary of the applicable method and the target discipline. Keep internal implementation terms in source notes. Write the scientific relation in ordinary English before shortening it for the page. For example, “We compared three model families on the same validation set. Each predicted both lift and drag coefficients.” This account tells the illustrator what to align, what to repeat and where the choice occurs. Keep the prose off the artwork.

## Divide the work between marks and words

**Identity** lets a reader follow the same subject across views. Carry a trial airfoil from the search panel to its position on a distance scale with the same distinctive marker. Keep its name stable. In this study, reserve “Frozen candidate” for the design selected for verification. A run identifier belongs in the source record.

**A label** names something the reader can point to. Place a condition above the views it governs, a quantity beside its axis and an operation at the place where inputs change or meet. A label midway between two arrows can easily attach to the wrong one. Move it closer or give it a short, unambiguous leader.

**The caption** explains how the authors obtained the quantity, expands abbreviations and gives conditions shared across the figure. Keep a condition in the panel if losing it would change the comparison. In paired CFD verification, “Fixed angle of attack and Reynolds number” can span both rows. The caption can explain that lift and thickness may differ.

## Choose English by what a reader points to

Use the established technical noun as the head of the phrase. Give peer marks the same grammatical role. A shared “Drift correction” heading can take “Linear” and “Quadratic” beside two alternatives. “Linear fit” paired with “Corrected signal” compares an operation with its output. If the two actually form a sequence, show that sequence. Avoid strings of nouns copied from code. “Test set model error review” could name several tasks. Use “Prediction error” at the comparison and “Test set” at the sample group if the source supports both.

Name the dimension over which a comparison runs. With two sensor columns and two correction rows, “Larger sensor mean” is ambiguous. Under “Mean validation error”, place “Maximum across sensors” at each row reduction and “Minimum across corrections” beside the comparison down the column. Show the selected pair leaving together. If brackets already identify the dimensions, “Maximum” and “Minimum” may suffice. Never print a nested sentence as a chain of little captions.

Try the words in the caption sentence, then read them at the mark. “Control off” denotes a condition, “Uncontrolled response” a response, and “Controller disabled” an implementation state requiring evidence. Preserve whatever distinction the experiment establishes. If the title already supplies the quantity, repeat only the changing condition. When a section grows into a paragraph of individually valid phrases, keep the comparison and the transferred object on the page, then move shared definitions and procedural detail to the caption.

## Edit the airfoil study where the meaning changes

These are worked decisions for one record. Reconstruct the new study before borrowing any of its words.

### Model selection

“Lift fit” and “Drag fit” converging on “Choice” suggest competing targets. Renaming the junction leaves the error intact. Align “Ridge regression”, “Gradient-boosted trees” and “Multilayer perceptron” as alternatives. Give each the same pair of outputs under shared headings “Lift coefficient” and “Drag coefficient”. Place “Model selection” where the families are compared using validation data. The caption can explain how the two normalized errors contribute to the selection score. A roadmap needs neither the scores nor the winning family.

Keep “Lift” and “Drag” on force arrows at the airfoil. Here the arrows supply the physical context. On an axis showing a dimensionless coefficient, dropping “coefficient” would change the quantity.

### Held-out evaluation and review

“Single test” could mean one case. Use “Held-out evaluation” where predictions from the frozen model meet the test targets. Connect those targets only to scoring. Label the outgoing information “Test summaries” where it reaches “Agent review”. State in the caption that the coordinator scored the predictions once and the agent received only summaries. “Unsealed test data” would suggest access the agent never had. If the single-use restriction is the point of the panel, keep “One-time held-out evaluation” in full.

“Training scales” leaves the denominator unclear. Under “RMSE in drag coefficient”, show the common error with two alternative denominators, “Training-set range” and “Training-set standard deviation”. Explain in the caption that the protocol left the denominator unspecified. Calling either one “Prespecified” would change the study. The review also discusses computing relative errors case by case before aggregation. If showing all conventions, give “Pointwise relative error” its own path into the root mean square. It cannot be grouped as a third training-set denominator. If the panel only covers the two training-based scales, identify that scope explicitly.

### Candidate screening

Attach “Nearest training sample” and “Trial design” to the respective marks. Put “Distance limit” beside the threshold on a scale labelled “Distance in standardized CST space”. This locates the training radius in design space and avoids implying a physical length or a confidence bound. The caption can define the limit as the 95th percentile of distances from each training sample to its nearest other training sample. Place “Ranking by predicted lift-to-drag ratio” after screening. Keep “predicted” to distinguish search from subsequent CFD verification.

## Shorten by reading the whole panel

Prefer familiar noun phrases in sentence case. Remove words already supplied by a shared heading before cutting a scientific qualifier. In a structural test, “Strain” above aligned traces makes “Measured” and “Predicted” sufficient beside their respective marks. In a control diagram, “Reference” and “Measured” beside two signals may suffice under “Pitch angle”. Keep “Pitch rate” explicit if a second sensor feeds back a different quantity. In a paired statistical plot, “Change since first visit” preserves a reference that “Change” alone loses.

Keep technical terms together across line breaks. Use upright black lettering for all non-formula text, including panel letters, units and keys. Put colour in the associated marks. Keep questions and instructions off the artwork.

Read the reduced panel with the caption covered. If a label could plausibly move to another mark, improve its placement or recover the missing noun. If the words are clear but the wrong comparison still reads naturally, change the grouping or connections before adding more text.

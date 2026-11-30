# MANU OS · Human review scorecard

Real standalone lab module from the S169 snapshot. Converts synthetic conversational evaluation reports into a structured rubric, with blank ratings for a person to fill. It deliberately does not calculate scores from model outputs.

`python review_scorecard.py synthetic-report.json --output-dir reports`

This is a review template, not the orchestration platform or a measured quality result. Tests in `../tests/`.

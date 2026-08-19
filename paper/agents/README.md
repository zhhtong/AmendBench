# Manuscript Review Agent Pack

This pack makes the intended multi-agent review workflow reusable with any compatible agent framework. Run the roles independently, preserve their raw outputs, then give all reviews to the senior editor. Do not let the editor silently replace a critical clinical-safety concern with a stylistic change.

1. `clinical_trials_reviewer.md` --- clinical/GCP boundary and operational-risk review.
2. `ai_methods_reviewer.md` --- methods, novelty, reproducibility, and evaluation review.
3. `senior_editor.md` --- evidence-proportional synthesis and preprint gate.

The prompts define review roles; they are not clinical decision systems and must not be used to approve protocol amendments.

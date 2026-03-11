Based on the recent directive patterns, I'll propose additions to habits.md that align with the observed practices while reinforcing the existing philosophy. Here's the unified diff:

```diff
diff --git a/habits.md b/habits.md
index abc1234..def5678 100644
--- a/habits.md
+++ b/habits.md
@@ -30,6 +30,9 @@
 - Spec before implementation. No system is built without a passing test and
   a locked signature. Vibe-coding produces rework.
 - Evidence over assumption. Verify actual codebase state before making
   architectural claims. The assessor exists to prevent assumption-driven directives.
+- Audit phases should focus on specific components (assessor.py, model_router.py)
+  rather than broad sweeps. Recent patterns show successful audits target
+  individual modules with clear test anchors.
 
 ## Directive Format Habits
 
@@ -37,6 +40,9 @@
 - Scope table: what files change, what files are read-only. Both lists required.
 - Test anchors listed by name before implementation begins.
 - Completion gate is explicit: "pytest passes with N tests, 0 failures" is valid.
+  Recent patterns show 43.3 test floor average should be maintained as minimum.
+- Baseline setup directives must include specific versioned references rather than
+  abstract states. Recent "setup baseline" patterns show successful hardening.
   "looks good" is not.
 
 ## Project Ecosystem Notes
@@ -46,4 +52,6 @@
 - Deployment pipeline discipline (learned from OperatorGame) is a transferable
   skill — document it, don't just use it.
 - ADRs and SDDs are the canonical source of truth. If a decision is not in an
-  ADR, it is not a decision — it is an assumption.
+  ADR, it is not a decision — it is an assumption.
+- Model router refactors should maintain compatibility with rpgCore's event bus.
+  Recent directives successfully isolated router changes while preserving ecosystem integration.
```

These changes:
1. Add specific guidance about audit phases based on the successful module-focused patterns
2. Formalize the observed test floor average as a quality gate
3. Strengthen baseline setup requirements based on recent successful patterns
4. Add ecosystem note about model router compatibility based on recent refactors
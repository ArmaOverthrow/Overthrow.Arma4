---
name: review-mobile
description: "Run a comprehensive, stack-aware mobile app quality review (auto-detects React Native/Expo, Flutter, native iOS, native Android, Capacitor). Usage: /review-mobile [scope]"
argument-hint: "[scope]"
user-invocable: true
---

Review the quality of a mobile app. Detect the stack first, then review the dimensions that apply to every mobile app, and the checks of that stack.

**Scope:** `$ARGUMENTS`: empty or `all` for everything, `universal` for the cross-stack dimensions only, one layer name (such as `touch`, `a11y`, `perf`, `security`, `lists`, `new-arch`, `metro`, or `types`), or `deep` to add the heavy commands.

## Harness

This command runs on any agent harness. Read `.beast-mode/harness.md` first.
It maps the neutral terms in this command to the tools of this harness.
Terms include: ask the user to choose, delegate to an agent, search the web,
and the harness skills directory. Use the mapped tool. Do not use a tool name
from another harness.

## Epic awareness

This command is epic-aware. Before resolving `$ARGUMENTS` to a feature path,
read `.beast-mode/epic-resolution.md` and apply its rules: detect epics by
`epic-overview.md`, resolve `<epic>/<feature>` references, fuzzy-fall-back into
epic folders for bare names, and operate across all of the epic's features when the target is an epic (aggregate findings, keep per-feature attribution).
If no epics exist in `docs/features/`, behave exactly as before.

`$ARGUMENTS` is normally a scope keyword. An epic name: detect the stack once, review the screens of every child feature (from the Key Files of each `context.md`), and show one summary with the feature name on each finding.

## Report first

This command reports, and the user picks what to fix. Apply no fix before the user picks it.

## Process

1. **Detect the stack,** the app directory, and the platforms that ship: React Native with or without Expo (`package.json`), Flutter (`pubspec.yaml`), Capacitor or Ionic (`capacitor.config.*`, `ionic.config.json`), native iOS (`*.xcodeproj`, `Package.swift`), or native Android (`build.gradle*`). Read the versions of the framework, and of the list, the animation, the router, and the image libraries. Announce the stack and the versions before the review.
2. **Review the universal dimensions:** touch targets (44pt on iOS, 48dp on Android), accessibility (labels and roles, font scaling, reduce motion, focus order), colour contrast, the loading, the error, and the empty states, performance, secret storage (the OS secure store, never plain key-value storage), no secret in the bundle, validation of deep-link parameters, permissions, crash handling, offline behaviour, localisation and RTL, and the app config and assets.
3. **Review the stack.** Run the checks that the stack makes concrete: its lint, type, and build gate, its list, image, navigation, and animation rules, and its update and release config. Several rules depend on the major version of a library. Check each such rule against the current docs of the installed version: search the web, and do not rely on memory. With `deep`, also run the heavy commands of the stack, such as a bundle export, a doctor command, and a circular dependency check.
4. **Classify each finding,** with `file:line` and a fix: CRITICAL (a crash, data loss, a leaked secret, an unusable control, or a failed build), HIGH (an accessibility failure, an incompatibility with the installed versions, or a circular dependency), MEDIUM (a best-practice violation), LOW (polish), or INFO (a good pattern).
5. **Show the Findings Summary:** the stack and the versions, a table with one row per layer (status, and counts by severity), the findings by severity, what is already good, and each version note.
6. **Ask what to fix:** all, critical only, named items, or none. Wait for the answer.

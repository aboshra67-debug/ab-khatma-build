# AB Khatma — Android candidate status
Updated: 2026-12-31 (Cairo)
- Baseline: P156 / VC183, GitHub Actions 48851628672, commit 86f425944958c39bddcdc99f0b7654b6a97ee331. Installed version shown by Ahmad: 0.19.156-p156-lesson-navigation. The baseline branch had no root STATUS.md.
- Candidate: P157 / VC184. UI-only safe patch: participant names, compact header, collapsible stages, scrollable stage content, fixed audio/navigation and contextual pen access.
- Local checks: baseline changed-file SHA-256 checks against P156 workflow, git apply --check, git diff --check, JavaScript syntax.
- First CI run 52935009751: baseline and patch verified, browser provisioning blocked on unsupported Ubuntu 26.04; switched runner to Ubuntu 24.04.
- Second CI run 52935151577: portrait checks advanced to first landscape case, which failed due to insufficient content height; compacted header, participant strip, and footer in short landscape viewports.
- Pending: real-browser CI layout test, Android unit tests, signed release build, original signing certificate verification, and two-phone teacher/student test.
- No server or landing-page code changed; no production deployment. Candidate not yet approved for release.

# Code signing policy

AutoInput Studio is maintained by 4S Base. We are preparing an application for free code signing provided by [SignPath.io](https://signpath.io), with a certificate issued to [SignPath Foundation](https://signpath.org). Approval and production signatures are pending. The public 1.0.0 installer was released unsigned.

## Responsibilities and release process

The owner of this repository is the committer, reviewer of external contributions, and approver for production signing. Each signing request requires manual approval. SignPath requires multi-factor authentication for project members with repository or signing access.

The [Windows candidate workflow](.github/workflows/windows-candidate.yml) builds the application and installer from the selected Git commit on a GitHub-hosted Windows runner. Candidate artifacts are unsigned. The requested scope covers the project executable and installer. Third-party binaries, including the Python runtime and WebView2 integration libraries, retain their upstream signatures where provided.

Before publication, the approver must verify build provenance, sign the project executable, build the installer with that signed executable, and verify valid Authenticode signatures on both. Public Windows releases are distributed through this repository's Releases page.

## Privacy

Profiles, preferences, key sequences and click areas are stored locally. The GitHub update check runs at startup and requests the latest published release. GitHub receives ordinary connection and HTTP request information, such as the IP address and user agent. The request contains no profiles, captured keys or target window titles. Opening a release link launches the user's browser. The desktop interface uses the Microsoft Edge WebView2 Runtime.

See the [GitHub privacy statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement) and the [Microsoft privacy statement](https://privacy.microsoft.com/privacystatement).

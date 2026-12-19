# Code signing policy

Free code signing provided by [SignPath.io](https://about.signpath.io), certificate by
[SignPath Foundation](https://signpath.org).

## What is signed

Only `UniversalDownloader.exe`, the program published on the
[releases page](https://github.com/AndresGalindoEscalante/UniversalDownloader/releases).

It is built from this repository by the [Build](.github/workflows/build.yml) workflow on
GitHub-hosted runners. The workflow also builds the bundled minimal ffmpeg from source
([ffmpeg-minimal](ffmpeg-minimal/README.md)); the other bundled programs (Python, yt-dlp, Deno and
their dependencies) are their official unmodified releases, listed in [licenses](licenses/README.md).
Release builds come only from version tags, and every release signing request is approved by hand.

## Team roles

The project has a single maintainer:

| Role | Members |
|---|---|
| Committers and reviewers | [AndresGalindoEscalante](https://github.com/AndresGalindoEscalante) |
| Approvers | [AndresGalindoEscalante](https://github.com/AndresGalindoEscalante) |

Changes from anyone else, including changes written with the help of AI tools, are reviewed by the
maintainer before they are merged. All members use multi-factor authentication on GitHub and SignPath.

## Privacy policy

This program will not transfer any information to other networked systems unless specifically
requested by the user or the person installing or operating it, with these exceptions:

- **Downloads:** it connects to the sites of the links the user pastes, to download them. To download
  from sites that need a login, it reads the user's Firefox cookies for that site and sends them only to
  that site.
- **New versions of the program:** at startup it asks GitHub (`api.github.com`) for the latest release
  of UniversalDownloader. It can be turned off in **Options**.
- **yt-dlp updates:** at startup it asks GitHub for the latest yt-dlp release and, if it is newer,
  downloads it from GitHub and checks its SHA-256 checksum before using it. It can be turned off in
  **Options**.

These requests send nothing about the user or their downloads beyond what any web request includes
(such as the IP address). See also the privacy policies of
[GitHub](https://docs.github.com/site-policy/privacy-policies/github-general-privacy-statement) and of
the sites the user downloads from.

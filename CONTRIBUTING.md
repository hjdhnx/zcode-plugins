# Contributing to hjdhnx/zcode-plugins

Thanks for improving this marketplace! Issues and focused PRs are welcome.

## Adding a plugin

1. Create `plugins/<kebab-case-name>/` with:
   - `.zcode-plugin/plugin.json` (`name`, `version`, `description`, `description_i18n`, `author`, `skills`)
   - `skills/<skill-name>/SKILL.md` (frontmatter `name` + `description`)
   - `README.md` and `README_CN.md` (purpose, dependencies, network access, side effects, licenses)
   - `LICENSE` / `NOTICE` when third-party code or assets are involved
2. Register it in root `marketplace.json`:
   - `name`, `source: "./plugins/<name>"`, `version` (must equal the manifest), `description`,
     `description_i18n: { "en": ..., "zh-CN": ... }`, `category`, `tags`, `icon`.
3. Put the plugin icon at `assets/<name>/icon.png` (square PNG, 256×256 or 512×512 recommended)
   and reference it:
   `"icon": "https://raw.githubusercontent.com/hjdhnx/zcode-plugins/main/assets/<name>/icon.png"`
   ZCode only renders icons whose listing `icon` is an `https://` URL — a missing entry shows the
   generic placeholder icon.
4. Keep binaries, toolchains, caches and secrets out of the repository (see `.gitignore`).
5. Verify locally and open a PR:

```shell
python3 scripts/validate.py
git diff --check
```

## Versioning

Any change to installable plugin content (manifest, skills, scripts, README inside plugins/)
requires a semver bump in **both** `.zcode-plugin/plugin.json` and the `marketplace.json` entry.
Published versions are immutable.

## Reporting issues

Open a GitHub issue with: ZCode version, OS, the plugin + version, exact command/prompt,
expected vs actual output, and any error lines.

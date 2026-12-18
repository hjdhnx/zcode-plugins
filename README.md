# hjdhnx ZCode Plugins

[![validate](https://github.com/hjdhnx/zcode-plugins/actions/workflows/validate.yml/badge.svg)](https://github.com/hjdhnx/zcode-plugins/actions/workflows/validate.yml)
[![license](https://img.shields.io/github/license/hjdhnx/zcode-plugins)](./LICENSE)
[![stars](https://img.shields.io/github/stars/hjdhnx/zcode-plugins?style=social)](https://github.com/hjdhnx/zcode-plugins/stargazers)

[中文](./README_CN.md) · [Contributing](./CONTRIBUTING.md)

![ipa-build hero](./assets/ipa-build/hero.png)

An open-source [ZCode](https://zcode.z.ai) plugin marketplace by [hjdhnx](https://github.com/hjdhnx):
practical developer tools packaged as ZCode skills, ready to install from **Plugin Marketplace → Add**.

## Add this marketplace to ZCode

1. Open **Plugin Marketplace → Add → Add Plugin Marketplace**.
2. Paste the repository address: `hjdhnx/zcode-plugins` (or `https://github.com/hjdhnx/zcode-plugins`).
3. Open **Personal → `hjdhnx-zcode-plugins`**, pick a plugin and click **Install**.
4. Manage installed plugins under **Settings → Plugins**.

## Plugins

| Plugin | Category | Description |
| --- | --- | --- |
| [**ipa-build**](./plugins/ipa-build) | `developer-tools` | Build installable `.ipa` from iOS sources, `.app` or existing `.ipa` (iPhoneOS 16.5 SDK + zsign, bundle-id retagging, resigning, certificate signing, Swift/SwiftUI → Objective-C conversion). Also renames, aligns and resigns Android APKs, and builds APKs from Java sources. No JDK or Android SDK needed for APK rename/sign. |

### ipa-build

![icon](./assets/ipa-build/icon.png)

- Cross-compile `.m/.mm/.c/.cpp` with `clang -target arm64-apple-ios<ver>` against the bundled iPhoneOS 16.5 SDK.
- `pack` a `.app`, `resign` an `.ipa`, change bundle id / display name / version / icon; ad-hoc or real certificate (`--p12 --prov --password`, password via `IPA_CERT_PASSWORD`).
- Inspect any `.ipa`/`.app`: architecture, identifier, minimum iOS, signature state (CMS / ad-hoc / unsigned).
- Android side: `apk info | rename | align | sign | build | make | new`, pure Python stdlib.
- Toolchain defaults to a non-system drive `\zcode-toolchain` on Windows (`~/.ipa-toolchain` on macOS/Linux; override with `IPA_HOME`), so temp files stay off C:.
  Vendor files are fetched on first use from the pinned upstream commit and verified by sha256.

## Repository layout

```text
zcode-plugins/
├── marketplace.json          # marketplace catalog (edit this when adding a plugin)
├── plugins/<name>/           # installable plugin source
├── assets/<name>/icon.png    # square PNG icons referenced by marketplace entries
├── scripts/validate.py       # local validator (runs in CI)
└── .github/workflows/        # CI: validate + compile checks
```

## Contributing

Issues and PRs are welcome — see [CONTRIBUTING.md](./CONTRIBUTING.md).

```shell
python3 scripts/validate.py
```

If this marketplace or `ipa-build` helps you, please **star the repo** so more ZCode users can find it.
Sharing your plugin or feedback in the ZCode plugin developer community (Discord / Feishu) also helps a lot.

## License

Marketplace metadata and plugin source are MIT-licensed unless a plugin's own `NOTICE` states otherwise.
Third-party components keep their original licenses (see each plugin's `NOTICE`/`LICENSE`).

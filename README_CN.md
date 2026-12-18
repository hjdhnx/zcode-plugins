# hjdhnx 的 ZCode 插件市场

[![validate](https://github.com/hjdhnx/zcode-plugins/actions/workflows/validate.yml/badge.svg)](https://github.com/hjdhnx/zcode-plugins/actions/workflows/validate.yml)
[![license](https://img.shields.io/github/license/hjdhnx/zcode-plugins)](./LICENSE)
[![stars](https://img.shields.io/github/stars/hjdhnx/zcode-plugins?style=social)](https://github.com/hjdhnx/zcode-plugins/stargazers)

[English](./README.md) · [参与贡献](./CONTRIBUTING.md)

![ipa-build 横幅](./assets/ipa-build/hero.png)

[hjdhnx](https://github.com/hjdhnx) 维护的开源 [ZCode](https://zcode.z.ai) 插件市场：
把实用的开发者工具打包成 ZCode 技能插件，在插件市场里填仓库地址即可安装。

## 把本市场添加到 ZCode

1. 打开 **插件市场 → 添加 → 添加插件市场**。
2. 粘贴仓库地址：`hjdhnx/zcode-plugins`（或 `https://github.com/hjdhnx/zcode-plugins`）。
3. 打开 **个人 → `hjdhnx-zcode-plugins`**，选择插件点击 **安装**。
4. 之后在 **设置 → 插件** 里管理已安装插件。

## 插件列表

| 插件 | 分类 | 说明 |
| --- | --- | --- |
| [**ipa-build**](./plugins/ipa-build) | `developer-tools` | 从 iOS 源码 / `.app` / 已有 `.ipa` 产出可安装的 `.ipa`（iPhoneOS 16.5 SDK + zsign，支持改 bundle id、重签名、证书签名、Swift/SwiftUI 转 Objective-C 再编）。同时支持 Android APK 改包名、对齐、重签以及从 Java 源码编出 APK，改包名/重签不需要 JDK 和 Android SDK。 |

### ipa-build

![图标](./assets/ipa-build/icon.png)

- 用 `clang -target arm64-apple-ios<ver>` 配合自带 iPhoneOS 16.5 SDK 交叉编译 `.m/.mm/.c/.cpp`。
- `pack` 现成 `.app`，`resign` 已有 `.ipa`，可改 bundle id / 显示名 / 版本 / 图标；支持 ad-hoc 或真证书签名（`--p12 --prov --password`，密码优先走 `IPA_CERT_PASSWORD`）。
- `info` 查看任意 `.ipa`/`.app`：架构、标识符、最低系统、签名状态（真证书 / ad-hoc / 没签）。
- Android 侧：`apk info | rename | align | sign | build | make | new`，纯 Python 标准库实现。
- 工具链默认位于非系统盘 `\zcode-toolchain`（Windows 自动选非系统固定盘；macOS/Linux 为 `~/.ipa-toolchain`，可用 `IPA_HOME` 覆盖），临时文件不写 C 盘；首次运行缺 vendor 文件时从上游固定提交下载并校验 sha256。

## 仓库结构

```text
zcode-plugins/
├── marketplace.json          # 市场清单（新增插件时改这里）
├── plugins/<name>/           # 可安装插件源码
├── assets/<name>/icon.png    # 市场条目引用的正方形 PNG 图标
├── scripts/validate.py       # 本地校验脚本（CI 同步运行）
└── .github/workflows/        # CI：校验 + 语法编译检查
```

## 参与贡献

欢迎提 Issue 和 PR，详见 [CONTRIBUTING.md](./CONTRIBUTING.md)。

```shell
python3 scripts/validate.py
```

如果这个市场或 `ipa-build` 对你有帮助，欢迎点个 **Star**，让更多 ZCode 用户看到；
也欢迎在 ZCode 插件开发者社区（Discord / 飞书群）分享你的使用反馈或新插件。

## 许可

除非插件自身的 `NOTICE` 另有说明，市场元数据与插件源码均按 MIT 许可发布。
第三方组件保留各自的原始许可（见各插件 `NOTICE` / `LICENSE`）。

# Third-party notices

Original project code, documentation and generated geometric artwork are licensed under AGPL-3.0-or-later (see `LICENSE`). The following dependencies and upstream submodules retain their own licenses.

| Project / package | Pinned version or commit | License | Use |
| --- | --- | --- | --- |
| [Wenyan Core](https://github.com/caol64/wenyan-core) / `@wenyan-md/core` | 3.0.12; inspected commit `b1c9edc7c13b8a5e110d29266aa849dfbc4dc6ef` | Apache-2.0 | Markdown rendering |
| [gzh-design-skill](https://github.com/isjiamu/gzh-design-skill) | `750a50dffdc4abb5e853b98136dad13a57e64ce3` | AGPL-3.0-or-later | Two component references and optional validator |
| [WeChat article structure checker](https://github.com/wechatjs/verify-article-structure-spec) / `verify-article-structure` | 0.2.30; inspected commit `c04fb843fd678e5806bda9cae190e913224caa49` | MIT | Article structure validation |
| [jsdom](https://github.com/jsdom/jsdom) | 27.4.0 | MIT | HTML processing |
| [Playwright](https://github.com/microsoft/playwright) | 1.58.2 | Apache-2.0 | Browser rendering and previews |
| [pngjs](https://github.com/pngjs/pngjs) | 7.0.0 | MIT | Preview slicing |

## Source submodules

| Repository | Local path | Locked commit |
| --- | --- | --- |
| gzh-design-skill | `vendor/gzh-design` | `750a50dffdc4abb5e853b98136dad13a57e64ce3` |

Git submodules preserve upstream sources, copyright notices and licenses without modification. Initialize them with `git submodule update --init --recursive`. The component references are `references/theme-graphite-minimal.md` and `references/theme-olive-journal.md`; the optional validator is `scripts/validate_gzh_html.py` within the gzh-design submodule. The structure checker is installed from the pinned npm package, which retains its MIT license. Its upstream repository and historical article fixtures are not included in the distribution.

## Installed dependencies

`package-lock.json` records exact package versions and integrity values, including transitive dependencies. Installed packages retain their license and notice files in `node_modules`. Playwright installs its browser runtime separately with its accompanying notices. The release archive includes project sources and submodule sources with their notices; install npm dependencies with `npm ci --ignore-scripts`.

The installed lockfile inventory is recorded in `references/dependency-licenses.json`. khroma 2.1.0 omits the package.json license field; its distributed `license` file specifies MIT.

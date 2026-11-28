This repository is the portable `wechat-mp-layout` skill. Start with `SKILL.md`.

- Keep article materials, account profiles and research originals in ignored `workspace/` or an external workspace.
- Use `scripts/wechat.py` for rendering, previews, validation and review records. Read only the relevant reference or recipe.
- Preserve the visual behavior of existing cases when changing metadata or documentation.
- Preserve upstream licenses and file provenance in `vendor/` and `THIRD_PARTY_NOTICES.md`.
- For runtime or case changes run `npm test`, `npm run test:layout`, `npm run test:catalog` and `npm run test:release`; visually inspect changed layouts.
- Keep case sources, renders and screenshots consistent. Record WeChat acceptance only with actual target evidence.
- Use relative paths in stored metadata and documentation. Export release files from Git, as described in `references/maintenance.md`.

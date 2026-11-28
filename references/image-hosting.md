# 图片托管与本机凭据

用于将已确认的文章图片变成跨编辑器可访问的 HTTPS 资源。图床服务依用户选择，不把真实账号或凭据内置进这个可移植 Skill。当前任务已明确授权的服务与素材可直接沿用，不需要每张图重复询问；持有密钥不意味着可以公开任意本地文件。

## 密钥放在哪里

使用环境变量 `WECHAT_IMAGE_API_KEY` 或系统凭据服务提供密钥。请求认证与图片直链分开；公开清单仅保存 URL、尺寸和内容哈希。

## s.ee：已验证的请求方式

官方入口：[API 概览](https://s.ee/docs/zh-CN/developers/api/)、[上传文件](https://s.ee/docs/zh-CN/api/UploadFile/)、[SM.MS 兼容上传](https://s.ee/docs/zh-CN/developers/smms-compatibility/)。

s.ee 的 multipart 接口用法：

- `POST https://s.ee/api/v1/file/upload`。
- multipart/form-data，文件字段 **`smfile`**。
- `Authorization` 请求头直接填写 API key，**本条已验证写法不加 `Bearer ` 前缀**。
- 使用 curl 自带的 multipart 编码；不手工拼 boundary。
- 只取返回的 `data.url` 作为图片直链。`data.page` 是分享页，不能放进 `<img src>`；`data.delete`、`data.hash` 等删除凭据不能放进公开交付包。

下面是单图请求示例；先将两个路径替换为本篇实际路径。密钥从环境变量经标准输入传给 curl，不出现在进程命令参数里。输出只保存公开图片信息；请求失败不自动循环重传。

```sh
python3 - assets/poster.png output/hosted-image.json <<'PY'
import hashlib, json, os, subprocess, sys
from pathlib import Path
from urllib.parse import urlparse

image_path, manifest = map(Path, sys.argv[1:])
if not image_path.is_file():
    raise SystemExit('Image file does not exist')
key = os.environ.get('WECHAT_IMAGE_API_KEY', '')
if not key or any(c in key for c in '\r\n'):
    raise SystemExit('Invalid local credential')
result = subprocess.run([
    'curl', '--config', '-', '--silent', '--show-error',
    '--fail-with-body', '--max-time', '45',
    '-X', 'POST', 'https://s.ee/api/v1/file/upload',
    '-F', 'smfile=@' + str(image_path.resolve()),
], input='header = ' + json.dumps('Authorization: ' + key) + '\n',
   text=True, capture_output=True)
try:
    response = json.loads(result.stdout)
except ValueError:
    raise SystemExit('Upload returned no valid JSON; inspect status without exposing credentials')
data = response.get('data') or {}
url = data.get('url', '')
parsed = urlparse(url)
if result.returncode or response.get('code') != 200 or parsed.scheme != 'https' or not parsed.netloc or parsed.username:
    raise SystemExit('Upload failed; no success recorded')
record = {
    'asset': image_path.name,
    'sha256': hashlib.sha256(image_path.read_bytes()).hexdigest(),
    'url': url,
    'file_id': data.get('file_id'),
    'width': data.get('width'),
    'height': data.get('height'),
}
manifest.parent.mkdir(parents=True, exist_ok=True)
manifest.write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(record, ensure_ascii=False))
PY
```

该示例完成上传和公开清单，不替代下面的交付验证。批量上传时按文件保存成功记录，避免某一张失败后丢失前面的结果。

## 从上传到交付

1. 优先复用本篇或外部账号档案已有的图片清单。以原图 SHA-256 比对；内容相同且直链仍可匿名访问时无需再上传。图片发生变化后需上传新文件，不继续引用旧图。尾图和海报均保留原图比例及二维码，不为上传重新生成。
2. 上传成功后保存公开直链、原图文件名、SHA-256、尺寸及必要的文件 ID。清单不包含 API key、完整服务器响应或删除凭据。失败时说明实际阶段，不把尝试当成成功；若请求结果不确定，先查上传历史，避免盲目重传。
3. 用**不带认证信息**的请求验证直链可读取真实图片；必要时检查 `Content-Type` 与解码尺寸。对要求原图保真的文件，比对匿名下载内容的 SHA-256。公开文章不要使用需登录、带凭据或短期签名过期的下载链接。
4. 同时替换最终正文和可重建的源文件/图片映射。保留本地原图作备份，但最终在线版本不能仍依赖 `file://`、相对本地图片目录或 data URL。只有图床链接已验证后，才将图片交付标记为完成。
5. 使用 `scripts/wechat.py render` 重建、`validate` 检查，再用 `preview --strict` 对真实远程图片版本生成手机预览并看图。最后更新文件包和报告，检查是否混入凭据或旧的失败状态。

上传成功和浏览器预览通过，都不等于微信后台已经转存图片。公众号导入后仍需检查实际手机显示；在取得目标证据前，保留 `wechat_verified: false`。图床操作也不授权创建公众号草稿或群发。

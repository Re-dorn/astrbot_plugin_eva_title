# astrbot_plugin_eva_title

基于上游 EVA 浏览器渲染链路整理而成的 AstrBot EVA 标题插件。

正式版只保留浏览器出图方式，并固定为单次请求单次浏览器生命周期：
- 收到 `/eva` 后冷启动浏览器
- 生成 PNG
- 立即关闭浏览器

## 命令

- `/eva [style] [color] <text...>`
- `/eva help`

规则：
- `style` 可省略，省略时默认 `e26`
- 省略 `style` 时，默认配色为 `红底白字`
- `color` 可省略，省略时使用该样式原始默认配色
- 文本用空格分段，不支持段内空格
- 若第一个文本刚好等于样式 ID，会被当作样式解析
- 若第二个文本刚好等于配色名，会被当作配色解析
- `e25-2` 不开放

配色名：
- `黑底白字`
- `白底黑字`
- `黑底红字`
- `红底白字`
- `黑底黄字`

示例：

```text
/eva e13 黑底白字 使徒 侵入 第拾参話
/eva 世界の中心でアイを叫んだけもの 最終話
/eva eng-title 黑底黄字 THE-FINAL-MESSAGE
/eva help
```

## 安装依赖

```bash
cd /home/ubuntu/code/astrbot_plugin_eva_title
python3 -m pip install --user -r requirements.txt
python3 -m playwright install chromium
```

如当前系统缺少 Chromium 运行依赖，可额外执行：

```bash
python3 -m playwright install-deps chromium
```

## 配置项

- `request_timeout_sec`: 单次浏览器渲染超时秒数，默认 `15`
- `browser_executable_path`: 指定浏览器可执行文件路径，可留空

## 测试

```bash
cd /home/ubuntu/code/astrbot_plugin_eva_title
python3 -m unittest discover -s tests -v
```

当前测试覆盖：
- 样式目录提取与默认配色映射
- `/eva` 参数解析
- 单请求单浏览器生命周期
- 15 个开放样式的浏览器 PNG 出图

## 上游来源

浏览器渲染资源已整理进当前仓库的 `eva_title/browser_assets/`。
其中 Source Han Serif 字体以 WOFF2 格式随插件分发，用于控制插件市场安装包体积。

来源与本地适配说明见：

- [docs/upstream-reference.md](docs/upstream-reference.md)

## 许可

本仓库代码以 `MIT` 许可发布。上游浏览器渲染资源来自 `itorr/eva-title`，字体许可见 `eva_title/browser_assets/SourceHanSerif-LICENSE.txt`。

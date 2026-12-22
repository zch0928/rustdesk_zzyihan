# 依涵RustDesk

这是基于 RustDesk OSS 的个人客户端。默认连接 `rd.zzyihan.cn`，中继使用 TCP 21117。默认服务器公钥随客户端公开，私钥只能保存在服务器。使用服务器默认端口，无须 Pro API。

## 下载与构建

在 [Actions](https://github.com/zch0928/rustdesk_zzyihan/actions) 打开 **依涵RustDesk** 运行记录，从 Artifacts 下载对应平台的压缩包。产物保留 7 天。仅此工作流应用定制，原版发布工作流不包含这些改动。

在 `yihandesk` 分支编辑 [build.txt](build.txt)，首行选 `windows`、`macos`、`android`、`all` 或 `check`。第二行可递增序号以重复触发同一目标。提交到该分支后检查 Actions。如果 Fork 未开启 Actions，先在 Actions 页面审核并启用工作流。合入默认分支后也可手动 Run workflow。check 使用测试数据校验子模块和替换目标，不产生安装包。

| 平台 | 产物 | 限制 |
| --- | --- | --- |
| Windows x64 | 自解压 EXE | 无商业代码签名 |
| macOS Intel / Apple Silicon | DMG | 未公证，未使用开发者证书签名 |
| Android ARM64 | APK | 使用上游测试签名配置，跨构建签名可能不同 |

安装前备份原版配置。沿用原版应用标识、服务名和系统图标，不能保证和原版并存。Android 签名不一致时不能覆盖安装。首次测试请保留其他远程访问途径。

## 验证与维护

1. 在新配置下启动，打开网络设置核对 ID 服务器、中继地址、公钥。已有用户保存的网络设置优先。
2. 在两台测试设备上确认均显示就绪，通过 ID 发起连接并在被控端批准。分别验证鼠标、键盘、剪贴板和断开重连。
3. 换钥时同步修改 [prepare.py](prepare.py) 的默认公钥或同时设置仓库 Actions 变量 YIHAN_HOST、YIHAN_KEY 后重新构建。不要上传私钥、密码或签名证书。
4. 本地构建需在干净的递归检出中先执行 `python3 yihan/prepare.py`，再按上游平台步骤编译。脚本直接修改工作树和子模块，不要在含有未提交修改的目录重复运行。

构建流程从同一版本的 [Flutter 工作流](../.github/workflows/flutter-build.yml) 提取。同步上游时应对照更新，先运行 check。保留原项目许可和版权声明。

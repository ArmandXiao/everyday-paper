# 🚀 Claude Code 配置一键备份恢复

> 再也不用担心换电脑重新配置 Claude Code 了！

## 📖 快速开始

### 备份当前配置

```bash
# 运行备份脚本
./backup-claude-config.sh
```

备份完成后会生成：
- 📦 `~/claude-code-backups/claude-config-YYYYMMDD_HHMMSS.tar.gz`

### 在新电脑恢复

```bash
# 1. 安装 Node.js 和 Claude Code
npm install -g @anthropic-ai/claude-code

# 2. 解压备份文件
tar -xzf claude-config-YYYYMMDD_HHMMSS.tar.gz
cd claude-config-YYYYMMDD_HHMMSS

# 3. 一键恢复
./restore.sh
```

## ✨ 功能特点

- ✅ **完整配置**: 备份所有插件、设置、技能
- 🔒 **安全可靠**: 自动排除敏感信息和缓存
- 🤖 **自动化**: 一键备份 + 一键恢复
- 📋 **详细信息**: 记录系统环境和版本信息

## 📁 备份内容

### 包含的文件
- `settings.json` - 核心配置
- `plugins/` - 所有插件
- `skills/` - 自定义技能
- `homunculus/` - 项目配置
- `claude-env.txt` - 环境变量
- `system-info.txt` - 系统信息
- `restore.sh` - 自动恢复脚本

### 排除的文件（隐私安全）
- `sessions/` - 会话历史
- `history.jsonl` - 命令历史
- `cache/` - 缓存文件
- `bash-commands.log` - 命令日志

## 🛠 当前配置概览

- **插件**: ECC, Claude HUD, OMC, 官方设置工具
- **模型**: Sonnet 4.6 (1M context)
- **状态栏**: HUD 插件
- **特殊设置**: 危险模式已启用

## 📚 详细文档

查看 [CLAUDE_CODE_SETUP.md](./CLAUDE_CODE_SETUP.md) 获取详细的安装和配置说明。
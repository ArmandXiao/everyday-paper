# Claude Code 配置备份与恢复指南

这个文档说明如何在新电脑上快速恢复你的 Claude Code 配置环境，包括所有插件、设置和项目配置。

## 📋 概述

Claude Code 的所有配置都保存在 `~/.claude/` 目录中，包括：
- 插件安装和配置
- 全局设置
- 项目配置
- 技能 (skills)
- 会话历史和缓存

## 🔧 当前配置说明

### 已安装的插件

1. **ecc (Everything Claude Code)** - 增强功能集合
   - 来源: `https://github.com/affaan-m/everything-claude-code.git`
   
2. **claude-hud** - 状态栏显示
   - 来源: `https://github.com/jarrodwatts/claude-hud`
   
3. **oh-my-claudecode** - 扩展工具集
   - 来源: `https://github.com/Yeachan-Heo/oh-my-claudecode`
   
4. **claude-code-setup** - 官方设置工具
   - 来源: 官方插件市场

### 重要设置

- **模型配置**: Sonnet 4.6 (1M context)
- **本地 API 服务器**: `http://localhost:4141`
- **状态栏**: 使用 claude-hud 插件
- **危险模式**: 已启用（跳过权限提示）

## 💾 备份配置

### 1. 创建配置备份

```bash
# 创建备份目录
mkdir -p ~/claude-code-backup

# 备份整个 Claude 配置目录
cp -r ~/.claude ~/claude-code-backup/

# 备份环境变量（如果有的话）
env | grep -i claude > ~/claude-code-backup/claude-env.txt

# 创建备份压缩包
cd ~
tar -czf claude-code-config-$(date +%Y%m%d).tar.gz claude-code-backup/

echo "备份完成: claude-code-config-$(date +%Y%m%d).tar.gz"
```

### 2. 上传到 GitHub（可选）

```bash
# 在 GitHub 创建私有仓库 claude-code-config
git init claude-code-config
cd claude-code-config

# 复制配置（排除敏感信息）
cp -r ~/.claude .
rm -rf .claude/sessions .claude/history.jsonl .claude/cache

# 提交到 GitHub
git add .
git commit -m "Claude Code configuration backup"
git remote add origin https://github.com/yourusername/claude-code-config.git
git push -u origin main
```

## 🚀 新电脑恢复步骤

### 前提条件

1. **安装 Node.js**
```bash
# 使用 nvm 安装 Node.js (推荐)
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash
source ~/.bashrc
nvm install node
nvm use node
```

2. **安装 Claude Code CLI**
```bash
npm install -g @anthropic-ai/claude-code
```

### 方法 1: 从备份文件恢复

```bash
# 1. 下载备份文件到新电脑
# 2. 解压备份
tar -xzf claude-code-config-YYYYMMDD.tar.gz

# 3. 恢复配置
cp -r claude-code-backup/.claude ~/

# 4. 设置正确的权限
chmod 700 ~/.claude/sessions
chmod 700 ~/.claude/projects
chmod 600 ~/.claude/history.jsonl

# 5. 启动 Claude Code 验证
claude --version
```

### 方法 2: 从 GitHub 恢复

```bash
# 1. 克隆配置仓库
git clone https://github.com/yourusername/claude-code-config.git
cd claude-code-config

# 2. 恢复配置
cp -r .claude ~/

# 3. 设置权限
chmod 700 ~/.claude/sessions
chmod 700 ~/.claude/projects
```

### 方法 3: 手动重新安装（如果备份不可用）

```bash
# 1. 初始化 Claude Code
claude --help

# 2. 安装插件市场
claude install ecc@ecc
claude install claude-hud@claude-hud  
claude install oh-my-claudecode@omc
claude install claude-code-setup@claude-plugins-official

# 3. 恢复设置
cat > ~/.claude/settings.json << 'EOF'
{
  "env": {
    "ANTHROPIC_BASE_URL": "http://localhost:4141",
    "ANTHROPIC_AUTH_TOKEN": "dummy",
    "ANTHROPIC_MODEL": "claude-sonnet-4.5",
    "ANTHROPIC_SMALL_FAST_MODEL": "claude-haiku-4.5",
    "DISABLE_NON_ESSENTIAL_MODEL_CALLS": "1",
    "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"
  },
  "model": "sonnet[1m]",
  "statusLine": {
    "type": "command",
    "command": "bash -c 'plugin_dir=$(ls -d \"${CLAUDE_CONFIG_DIR:-$HOME/.claude}\"/plugins/cache/claude-hud/claude-hud/*/ 2>/dev/null | awk -F/ '\"'\"'{ print $(NF-1) \"\\t\" $(0) }'\"'\"' | sort -t. -k1,1n -k2,2n -k3,3n -k4,4n | tail -1 | cut -f2-); exec \"$(which node)\" \"${plugin_dir}dist/index.js\"'"
  },
  "enabledPlugins": {
    "ecc@ecc": true,
    "claude-hud@claude-hud": true,
    "claude-code-setup@claude-plugins-official": true,
    "oh-my-claudecode@omc": true
  },
  "extraKnownMarketplaces": {
    "ecc": {
      "source": {
        "source": "git",
        "url": "https://github.com/affaan-m/everything-claude-code.git"
      }
    },
    "claude-hud": {
      "source": {
        "source": "github",
        "repo": "jarrodwatts/claude-hud"
      }
    },
    "oh-my-claudecode": {
      "source": {
        "source": "github",
        "repo": "Yeachan-Heo/oh-my-claudecode"
      }
    }
  },
  "skipDangerousModePermissionPrompt": true
}
EOF
```

## ✅ 验证安装

```bash
# 1. 检查 Claude Code 版本
claude --version

# 2. 查看已安装插件
claude plugins list

# 3. 检查配置
claude config

# 4. 测试基本功能
claude "Hello, Claude Code!"

# 5. 验证状态栏（如果配置了 HUD）
# 启动 Claude Code，应该能看到状态栏信息
```

## 🔍 故障排除

### 常见问题

1. **插件安装失败**
```bash
# 清除插件缓存
rm -rf ~/.claude/plugins/cache
claude plugins refresh
```

2. **状态栏不显示**
```bash
# 检查 Node.js 路径
which node
# 更新 settings.json 中的 node 路径
```

3. **权限问题**
```bash
# 重置权限
chmod -R 755 ~/.claude
chmod 700 ~/.claude/sessions
chmod 700 ~/.claude/projects
```

4. **配置重置**
```bash
# 备份当前配置
mv ~/.claude ~/.claude.backup
# 重新初始化
claude --help
```

## 📝 注意事项

1. **敏感信息**: 备份时请注意排除包含 API 密钥的文件
2. **路径差异**: 不同操作系统的 Node.js 安装路径可能不同，需要调整 statusLine 配置
3. **版本兼容**: 确保新电脑上的 Claude Code 版本与备份时的版本兼容
4. **网络**: 某些插件可能需要网络访问来下载依赖

## 🔄 定期备份建议

建议每周或在重要配置更改后创建备份：

```bash
# 创建自动备份脚本
cat > ~/backup-claude-config.sh << 'EOF'
#!/bin/bash
BACKUP_DIR="$HOME/claude-backups"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/claude-config-$DATE.tar.gz"

mkdir -p "$BACKUP_DIR"
cd ~
tar --exclude='.claude/sessions' --exclude='.claude/cache' --exclude='.claude/history.jsonl' -czf "$BACKUP_FILE" .claude/

echo "备份完成: $BACKUP_FILE"
EOF

chmod +x ~/backup-claude-config.sh
```

这样你就可以快速在任何新电脑上恢复完整的 Claude Code 配置了！
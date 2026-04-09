#!/bin/bash

# Claude Code 配置备份脚本
# 使用方法: ./backup-claude-config.sh

set -e

# 配置
BACKUP_DIR="$HOME/claude-code-backups"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_NAME="claude-config-$DATE"
BACKUP_PATH="$BACKUP_DIR/$BACKUP_NAME"

echo "🔄 开始备份 Claude Code 配置..."

# 创建备份目录
mkdir -p "$BACKUP_DIR"
mkdir -p "$BACKUP_PATH"

# 检查 Claude 配置目录是否存在
if [ ! -d "$HOME/.claude" ]; then
    echo "❌ 错误: Claude 配置目录不存在 ($HOME/.claude)"
    exit 1
fi

echo "📁 复制配置文件..."

# 复制核心配置文件
cp -r "$HOME/.claude/settings.json" "$BACKUP_PATH/" 2>/dev/null || echo "⚠️  警告: settings.json 不存在"
cp -r "$HOME/.claude/plugins" "$BACKUP_PATH/" 2>/dev/null || echo "⚠️  警告: plugins 目录不存在"
cp -r "$HOME/.claude/skills" "$BACKUP_PATH/" 2>/dev/null || echo "⚠️  警告: skills 目录不存在"
cp -r "$HOME/.claude/homunculus" "$BACKUP_PATH/" 2>/dev/null || echo "⚠️  警告: homunculus 目录不存在"

# 排除敏感和临时文件
echo "🔒 排除敏感文件..."
exclude_patterns=(
    "sessions"
    "history.jsonl"
    "cache"
    "session-data"
    "shell-snapshots"
    "bash-commands.log"
    "cost-tracker.log"
    ".session-stats.json"
    "file-history"
    "session-env"
    "tasks"
    "metrics"
    "backups"
)

# 复制其他重要配置文件（排除敏感文件）
for item in "$HOME/.claude"/*; do
    basename_item=$(basename "$item")
    should_exclude=false

    for pattern in "${exclude_patterns[@]}"; do
        if [[ "$basename_item" == "$pattern" ]]; then
            should_exclude=true
            break
        fi
    done

    if [ "$should_exclude" = false ] && [ ! -f "$BACKUP_PATH/$basename_item" ] && [ ! -d "$BACKUP_PATH/$basename_item" ]; then
        cp -r "$item" "$BACKUP_PATH/" 2>/dev/null || echo "⚠️  警告: 无法复制 $basename_item"
    fi
done

# 创建环境变量备份
echo "🌍 备份环境变量..."
env | grep -i claude > "$BACKUP_PATH/claude-env.txt" 2>/dev/null || echo "# 没有找到 Claude 相关环境变量" > "$BACKUP_PATH/claude-env.txt"

# 创建系统信息
echo "💻 记录系统信息..."
cat > "$BACKUP_PATH/system-info.txt" << EOF
# 系统信息
操作系统: $(uname -a)
Node.js版本: $(node --version 2>/dev/null || echo "未安装")
npm版本: $(npm --version 2>/dev/null || echo "未安装")
Claude Code版本: $(claude --version 2>/dev/null || echo "未安装")
备份时间: $(date)
备份路径: $BACKUP_PATH

# Node.js 路径
$(which node 2>/dev/null || echo "Node.js 路径未找到")

# 已安装的全局 npm 包
$(npm list -g --depth=0 2>/dev/null || echo "无法获取 npm 包列表")
EOF

# 创建恢复脚本
echo "📜 生成恢复脚本..."
cat > "$BACKUP_PATH/restore.sh" << 'EOF'
#!/bin/bash

# Claude Code 配置恢复脚本
# 使用方法: ./restore.sh

set -e

echo "🚀 开始恢复 Claude Code 配置..."

# 检查是否已安装 Claude Code
if ! command -v claude &> /dev/null; then
    echo "❌ 错误: 请先安装 Claude Code CLI"
    echo "安装命令: npm install -g @anthropic-ai/claude-code"
    exit 1
fi

# 备份现有配置
if [ -d "$HOME/.claude" ]; then
    echo "💾 备份现有配置到 ~/.claude.backup.$(date +%Y%m%d_%H%M%S)"
    mv "$HOME/.claude" "$HOME/.claude.backup.$(date +%Y%m%d_%H%M%S)"
fi

# 创建 Claude 配置目录
mkdir -p "$HOME/.claude"

# 恢复配置文件
echo "📁 恢复配置文件..."
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

for item in "$SCRIPT_DIR"/*; do
    basename_item=$(basename "$item")
    if [ "$basename_item" != "restore.sh" ] && [ "$basename_item" != "claude-env.txt" ] && [ "$basename_item" != "system-info.txt" ]; then
        cp -r "$item" "$HOME/.claude/"
        echo "✅ 恢复: $basename_item"
    fi
done

# 设置正确的权限
echo "🔐 设置权限..."
chmod 755 "$HOME/.claude"
[ -d "$HOME/.claude/sessions" ] && chmod 700 "$HOME/.claude/sessions"
[ -d "$HOME/.claude/projects" ] && chmod 700 "$HOME/.claude/projects"
[ -f "$HOME/.claude/history.jsonl" ] && chmod 600 "$HOME/.claude/history.jsonl"

# 创建缺失的目录
mkdir -p "$HOME/.claude/sessions"
mkdir -p "$HOME/.claude/cache"
mkdir -p "$HOME/.claude/session-data"

echo "✅ 恢复完成！"
echo "💡 提示: 请检查 system-info.txt 确保 Node.js 路径正确"
echo "🔧 测试命令: claude --version"
EOF

chmod +x "$BACKUP_PATH/restore.sh"

# 创建压缩包
echo "📦 创建压缩包..."
cd "$BACKUP_DIR"
tar -czf "$BACKUP_NAME.tar.gz" "$BACKUP_NAME"

# 清理临时目录
rm -rf "$BACKUP_PATH"

echo "✅ 备份完成！"
echo ""
echo "📍 备份位置:"
echo "   压缩包: $BACKUP_DIR/$BACKUP_NAME.tar.gz"
echo ""
echo "🔧 恢复方法:"
echo "   1. 将压缩包传输到新电脑"
echo "   2. tar -xzf $BACKUP_NAME.tar.gz"
echo "   3. cd $BACKUP_NAME"
echo "   4. ./restore.sh"
echo ""
echo "📋 备份包含:"
echo "   ✓ Claude Code 设置 (settings.json)"
echo "   ✓ 已安装的插件"
echo "   ✓ 技能配置"
echo "   ✓ 项目配置"
echo "   ✓ 环境变量"
echo "   ✓ 系统信息"
echo "   ✓ 自动恢复脚本"
echo ""
echo "🔒 已排除敏感文件:"
echo "   ✓ 会话历史"
echo "   ✓ 缓存文件"
echo "   ✓ 临时文件"
echo ""

# 显示备份大小
BACKUP_SIZE=$(du -h "$BACKUP_DIR/$BACKUP_NAME.tar.gz" | cut -f1)
echo "💾 备份大小: $BACKUP_SIZE"
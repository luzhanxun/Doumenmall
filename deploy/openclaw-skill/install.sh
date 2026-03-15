#!/bin/bash
#
# Simple Installation Script for 生成斗买它结算单 Skill
# For OpenClaw with ~/.openclaw/workspace/skills/ structure
#

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OPENCLAW_SKILLS_DIR="$HOME/.openclaw/workspace/skills"
SKILL_NAME="生成斗买它结算单"

echo "========================================"
echo "Installing: $SKILL_NAME"
echo "========================================"
echo ""

# Step 1: Check Python
echo -e "${GREEN}[1/4] Checking Python...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: python3 not found${NC}"
    exit 1
fi
python3 --version

# Step 2: Install dependencies
echo -e "${GREEN}[2/4] Installing dependencies...${NC}"
if pip3 install -r "$SKILL_DIR/requirements.txt" --break-system-packages --quiet 2>/dev/null; then
    echo "  Installed via pip (--break-system-packages)"
elif pip3 install -r "$SKILL_DIR/requirements.txt" --user --quiet 2>/dev/null; then
    echo "  Installed via pip (--user)"
elif command -v apt-get &> /dev/null; then
    sudo apt-get install -y -qq python3-pandas python3-openpyxl 2>/dev/null && \
        echo "  Installed via apt" || \
        echo -e "${YELLOW}  Warning: Could not install dependencies automatically${NC}"
else
    echo -e "${YELLOW}  Please install manually: pip3 install pandas openpyxl${NC}"
fi

# Step 3: Copy skill files
echo -e "${GREEN}[3/4] Copying skill files...${NC}"

# Create skill directory in OpenClaw workspace
mkdir -p "$OPENCLAW_SKILLS_DIR/$SKILL_NAME"

# Copy all files
cp "$SKILL_DIR/SKILL.md" "$OPENCLAW_SKILLS_DIR/$SKILL_NAME/"
cp "$SKILL_DIR/generate_settlements_skill.py" "$OPENCLAW_SKILLS_DIR/$SKILL_NAME/"
cp "$SKILL_DIR/mapping.json" "$OPENCLAW_SKILLS_DIR/$SKILL_NAME/"
cp "$SKILL_DIR/template.xlsx" "$OPENCLAW_SKILLS_DIR/$SKILL_NAME/"
cp "$SKILL_DIR/requirements.txt" "$OPENCLAW_SKILLS_DIR/$SKILL_NAME/"

echo "  Copied to: $OPENCLAW_SKILLS_DIR/$SKILL_NAME/"

# Step 4: Set permissions
echo -e "${GREEN}[4/4] Setting permissions...${NC}"
chmod +x "$OPENCLAW_SKILLS_DIR/$SKILL_NAME/generate_settlements_skill.py"
chmod 644 "$OPENCLAW_SKILLS_DIR/$SKILL_NAME"/*
echo "  Done"

echo ""
echo "========================================"
echo -e "${GREEN}Installation Complete!${NC}"
echo "========================================"
echo ""
echo "Skill installed to: $OPENCLAW_SKILLS_DIR/$SKILL_NAME/"
echo ""
echo "Next steps:"
echo "1. Restart OpenClaw (if needed)"
echo "2. Test with: 生成斗买它结算单"
echo ""

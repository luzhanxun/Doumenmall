#!/bin/bash
#
# OpenClaw Skill Deployment Script
# For: 生成斗买它结算单 (Doumen Settlement Skill)
#
# Usage: ./deploy.sh [OPTIONS]
#
# Options:
#   --dry-run     Show what would be done without making changes
#   --help        Show this help message
#

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Default paths
SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Auto-detect OpenClaw skills directory
if [ -d "$HOME/.openclaw/workspace/skills" ]; then
    OPENCLAW_SKILLS_DIR="$HOME/.openclaw/workspace/skills"
elif [ -d "$HOME/.openclaw/skills" ]; then
    OPENCLAW_SKILLS_DIR="$HOME/.openclaw/skills"
else
    OPENCLAW_SKILLS_DIR="$HOME/.openclaw/workspace/skills"
fi
SYSTEM_SKILL_DIR="/opt/openclaw/skills/doumen-settlement"

# Parse arguments
DRY_RUN=false
SHOW_HELP=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --dry-run)
            DRY_RUN=true
            shift
            ;;
        --help)
            SHOW_HELP=true
            shift
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            echo "Use --help for usage information"
            exit 1
            ;;
    esac
done

if [ "$SHOW_HELP" = true ]; then
    head -20 "$0" | tail -15
    exit 0
fi

echo "========================================"
echo "Doumen Settlement Skill Deployment"
echo "========================================"
echo ""

# Check if running as root
if [ "$EUID" -eq 0 ]; then
    echo -e "${YELLOW}Warning: Running as root. Consider running as regular user.${NC}"
fi

# Step 1: Check Python installation
echo -e "${GREEN}[1/6] Checking Python installation...${NC}"
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "  Found: $PYTHON_VERSION"
else
    echo -e "${RED}Error: python3 not found. Please install Python 3.8+${NC}"
    exit 1
fi

# Step 2: Install Python dependencies
echo -e "${GREEN}[2/6] Installing Python dependencies...${NC}"
if [ "$DRY_RUN" = true ]; then
    echo "  [DRY RUN] pip3 install -r requirements.txt"
else
    if command -v pip3 &> /dev/null; then
        # Try different installation methods based on system
        # Method 1: Try with --break-system-packages (for Debian 12+, Ubuntu 24.04+)
        if pip3 install -r "$SKILL_DIR/requirements.txt" --break-system-packages --quiet 2>/dev/null; then
            echo "  Dependencies installed successfully (--break-system-packages)"
        # Method 2: Try with --user flag
        elif pip3 install -r "$SKILL_DIR/requirements.txt" --user --quiet 2>/dev/null; then
            echo "  Dependencies installed successfully (--user)"
        # Method 3: Try system packages
        elif command -v apt-get &> /dev/null; then
            echo -e "${YELLOW}  Trying to install via apt...${NC}"
            sudo apt-get update -qq
            sudo apt-get install -y -qq python3-pandas python3-openpyxl 2>/dev/null && \
                echo "  Dependencies installed via apt" || \
                echo -e "${YELLOW}  Apt installation failed. Try creating a virtual environment.${NC}"
        else
            echo -e "${YELLOW}Warning: Could not install dependencies automatically.${NC}"
            echo "  Please install manually with one of:"
            echo "    pip3 install --break-system-packages pandas openpyxl"
            echo "    pip3 install --user pandas openpyxl"
            echo "    sudo apt-get install python3-pandas python3-openpyxl"
        fi
    else
        echo -e "${YELLOW}Warning: pip3 not found. Please install dependencies manually:${NC}"
        echo "  pip3 install -r requirements.txt"
    fi
fi

# Step 3: Create OpenClaw skills directory
echo -e "${GREEN}[3/6] Setting up OpenClaw skills directory...${NC}"
if [ "$DRY_RUN" = true ]; then
    echo "  [DRY RUN] mkdir -p $OPENCLAW_SKILLS_DIR"
else
    mkdir -p "$OPENCLAW_SKILLS_DIR"
    echo "  Created: $OPENCLAW_SKILLS_DIR"
fi

# Step 4: Create system skill directory
echo -e "${GREEN}[4/6] Setting up system skill directory...${NC}"
if [ "$DRY_RUN" = true ]; then
    echo "  [DRY RUN] sudo mkdir -p $SYSTEM_SKILL_DIR"
    echo "  [DRY RUN] cp -r * $SYSTEM_SKILL_DIR/"
else
    if [ "$EUID" -eq 0 ] || sudo -n true 2>/dev/null; then
        mkdir -p "$SYSTEM_SKILL_DIR"
        cp -r "$SKILL_DIR"/* "$SYSTEM_SKILL_DIR/"
        echo "  Created: $SYSTEM_SKILL_DIR"
    else
        echo -e "${YELLOW}Skipping system directory (requires sudo). Install manually with:${NC}"
        echo "  sudo mkdir -p $SYSTEM_SKILL_DIR"
        echo "  sudo cp -r * $SYSTEM_SKILL_DIR/"
    fi
fi

# Step 5: Copy skill file to OpenClaw directory
echo -e "${GREEN}[5/6] Installing skill configuration...${NC}"
if [ "$DRY_RUN" = true ]; then
    echo "  [DRY RUN] cp 生成斗买它结算单.skill $OPENCLAW_SKILLS_DIR/"
else
    cp "$SKILL_DIR/生成斗买它结算单.skill" "$OPENCLAW_SKILLS_DIR/"
    echo "  Installed to: $OPENCLAW_SKILLS_DIR/生成斗买它结算单.skill"
fi

# Step 6: Set permissions
echo -e "${GREEN}[6/6] Setting file permissions...${NC}"
if [ "$DRY_RUN" = true ]; then
    echo "  [DRY RUN] chmod +x generate_settlements_skill.py"
    echo "  [DRY RUN] chmod 644 *.json *.xlsx *.skill"
else
    chmod +x "$SKILL_DIR/generate_settlements_skill.py"
    chmod 644 "$SKILL_DIR"/*.json "$SKILL_DIR"/*.xlsx "$SKILL_DIR"/*.skill 2>/dev/null || true
    echo "  Permissions set successfully"
fi

echo ""
echo "========================================"
echo -e "${GREEN}Deployment Complete!${NC}"
echo "========================================"
echo ""
echo "Next steps:"
echo "1. Restart OpenClaw service:"
echo "   sudo systemctl restart openclaw"
echo ""
echo "2. Test the skill with trigger phrase:"
echo "   生成斗买它结算单"
echo ""
echo "3. Check OpenClaw logs if needed:"
echo "   journalctl -u openclaw -f"
echo ""
echo "For manual testing:"
echo "  python3 $SKILL_DIR/generate_settlements_skill.py --orders <file.xlsx> --date_range \"2026 年 1 月到 2026 年 2 月\""

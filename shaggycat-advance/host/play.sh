#!/bin/sh
# play.sh stage keys prefix
cd "$(dirname "$0")/.."; a=""; for s in sv tick won dead X stage khp lives busy; do a="$a $(/opt/devkitpro/devkitARM/bin/arm-none-eabi-nm build/game.elf | awk -v s=$s '$3==s{print $1}')"; done; exec host/play shaggycat-advance.gba $1 $2 $3 $a

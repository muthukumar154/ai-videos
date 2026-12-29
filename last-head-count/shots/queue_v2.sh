#!/bin/zsh
# Waits for the scenes already rendering, then finishes and opens version 2.
cd "${0:A:h}/.."; while pgrep -f "[s]hots/final_cut.sh" >/dev/null; do sleep 5; done
export LANE1="s02 s04 s12 s10 s05" LANE2="knock s11 s14 s09 s13 s01 s03 s08"; exec ./shots/finish_v2.sh

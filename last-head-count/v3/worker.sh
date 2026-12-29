#!/bin/zsh
# Renders scenes at full quality as soon as they are passed. To add a scene: touch v3/queue/sXX.todo   Safe to start again after a stop.
cd "${0:A:h}/.."; B=/Applications/Blender.app/Contents/MacOS/Blender; setopt nullglob
while [ ! -f v3/queue/STOP ]; do
  while [ "$(pgrep -f '^/Applications/Blender.*v3/(movie|knock).py -- (s[0-9]+ final|render)' | wc -l)" -ge 2 ]; do sleep 5; done
  t=(v3/queue/*.todo); [ ${#t} -eq 0 ] && { sleep 5; continue; }
  n=${${t[1]:t}%.todo}; mv v3/queue/$n.todo v3/queue/$n.run 2>/dev/null || continue; echo "BEGIN $n $(date +%H:%M)"
  if [ $n = knock ]; then $B -b --factory-startup --python-exit-code 3 -P v3/knock.py -- render 1 360; else $B -b --factory-startup --python-exit-code 3 -P v3/movie.py -- $n final; fi 2>&1 | grep -E 'DONE|Error|error:|line [0-9]+,'
  if [ ${pipestatus[1]} -eq 0 ]; then mv v3/queue/$n.run v3/queue/$n.done; else mv v3/queue/$n.run v3/queue/$n.failed; fi; echo "END $n $(date +%H:%M)"
done

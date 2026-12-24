W="C:/Users/Владимир/AppData/Local/Temp/claude/s/789619246612/scratchpad"; R="$W/4f2ef802-7262-4a6d-b5be-fcb96bc86f30"; cd "$W/gen"
rm -rf "$R/project"; cp -r "$W/backup_v5" "$R/project"; python -I fix7.py "$R/project" && python -I fix8.py "$R/project" && python -I fix9.py "$R/project" && sed -i 's/cuts the laser and the motors together/cuts the laser and the shutter together/' "$R/project/main.asm.txt" && rm "$R/project"/*.tab.txt && python -I tabs2.py "$R/project"
rm -f "$R/project/preview.mesh.txt"

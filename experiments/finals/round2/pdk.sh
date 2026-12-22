#!/bin/bash
set -euo pipefail
dir=$(mktemp -d "$(realpath ../../..)/r2pdk.XXXXXXXX")
echo "$dir"
url=https://raw.githubusercontent.com/The-OpenROAD-Project/OpenROAD-flow-scripts/master/flow/platforms/nangate45
for f in lef/NangateOpenCellLibrary.tech.lef lef/NangateOpenCellLibrary.macro.lef lib/NangateOpenCellLibrary_typical.lib make_tracks.tcl setRC.tcl rcx_patterns.rules;do
 name=${f##*/}
 if [[ $name == NangateOpenCellLibrary.tech.lef ]];then name=tech.lef;fi
 curl -q -fsSL --connect-timeout 8 --max-time 25 --max-filesize 12000000 "$url/$f" -o "$dir/$name"
done
manifest=$(realpath round2/pdk.sha)
(cd "$dir";sha256sum -c "$manifest")
cmp "$dir/NangateOpenCellLibrary_typical.lib" ../../../vdot_ppa_study/pdk/nangate45/NangateOpenCellLibrary_typical.lib

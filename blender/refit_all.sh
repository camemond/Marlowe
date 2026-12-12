#!/bin/bash
# Refit the armor to the new base clothes (12 Dec 2026). See armor_refit.py. Usage: bash refit_all.sh [workdir]
set -e
B=$(cd "$(dirname "$0")" && pwd); M="$B/../models"; W=${1:-/tmp/armor_refit}; mkdir -p "$W"
TOPS="longsleeve tee plain collared flannel track hooded bomber leather varsity puffer denim"
for k in $TOPS; do
  python3 -I "$B/refit_base.py" "$M/Marlowe player rigged.blend" "$M/Marlowe player story parts.blend" $k "$W/base_$k.blend" >/dev/null
  python3 -I "$B/brass_set.py" "$W/base_$k.blend" "$W/bs_$k.blend" > "$W/bs_$k.log" 2>&1
  python3 -I "$B/carrier_fit.py" "$W/bs_$k.blend" "$W/base_$k.blend" Brass_plate_carrier | grep pulled
done
python3 -I "$B/armor_refit.py" "$M/Marlowe player brass set.blend" "$W" "$M/Marlowe player rigged.blend" | grep Fit_
python3 -I "$B/tiers.py" "$M/Marlowe player brass set.blend" "$M/Marlowe player armor tiers.blend" | grep tris
python3 -I "$B/moto_helmet.py" "$M/Marlowe player rigged.blend" "$M/Marlowe player moto helmet.blend" | grep tris

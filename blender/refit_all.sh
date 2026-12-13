#!/bin/bash
# Refit the armor to the new base clothes (12 Dec 2026). See armor_refit.py. Usage: bash refit_all.sh [workdir]
# The story parts' flannel is the regular-body one (13 Dec, story/flannel_swap.py); rerun that first if the story parts are rebuilt.
set -e
B=$(cd "$(dirname "$0")" && pwd); M="$B/../models"; W=${1:-/tmp/armor_refit}; mkdir -p "$W"
TOPS="longsleeve tee plain collared flannel track hooded bomber leather varsity puffer denim"
for k in $TOPS; do
  python3 -I "$B/refit_base.py" "$M/Marlowe player rigged.blend" "$M/Marlowe player story parts.blend" $k "$W/base_$k.blend" >/dev/null
  python3 -I "$B/brass_set.py" "$W/base_$k.blend" "$W/bs_$k.blend" > "$W/bs_$k.log" 2>&1
  python3 -I "$B/carrier_fit.py" "$W/bs_$k.blend" "$W/base_$k.blend" Brass_plate_carrier | grep pulled
done
python3 -I "$B/armor_refit.py" "$M/Marlowe player brass set.blend" "$W" "$M/Marlowe player rigged.blend" | grep Fit_
# clip fix: run every top through Relaxed/Walk/Jog, push the carrier (then the plates) out wherever the top comes through;
# twice, so the second run starts from the first run's fit and should report 0 everywhere (see the RESULT lines)
for pass in 1 2; do
  for k in $TOPS; do python3 -I "$B/carrier_clipfix.py" check "$M/Marlowe player brass set.blend" "$M/Marlowe player rigged.blend" "$M/Marlowe player story parts.blend" "$W/clip" $k | grep RESULT & done; wait
  python3 -I "$B/carrier_clipfix.py" merge "$M/Marlowe player brass set.blend" "$W/clip" | grep -c merged
done
# plate side walls down to the carrier fabric (Cam: "Give the plates sides so they don't look like they're floating"); 1 cm plates 1 cm off the fabric, pouches on the plate
python3 -I "$B/plate_sides.py" "$M/Marlowe player brass set.blend" | grep tris
python3 -I "$B/tiers.py" "$M/Marlowe player brass set.blend" "$M/Marlowe player armor tiers.blend" | grep tris
python3 -I "$B/moto_helmet.py" "$M/Marlowe player rigged.blend" "$M/Marlowe player moto helmet.blend" | grep tris

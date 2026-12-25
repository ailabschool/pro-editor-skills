#!/bin/bash
# turno.sh previa|final|audio comando…  → espera su turno para no tumbar la máquina cuando varios agentes comparten una sola.
# «previa» deja pasar 2 a la vez; lo demás, de uno en uno. TURNO_PREVIAS=3 cambia el cupo. Necesita flock (Linux).
[ $# -ge 2 ] || { sed -n 2,3p "$0"; exit 2; }
k=$1; shift; n=1; [ "$k" = previa ] && n=${TURNO_PREVIAS:-2}; D=${TURNO_DIR:-/tmp/turnos}; mkdir -p "$D"
while :; do for i in $(seq 1 "$n"); do exec 9>"$D/$k.$i"; if flock -n 9; then "$@"; exit $?; fi; done; sleep 2; done

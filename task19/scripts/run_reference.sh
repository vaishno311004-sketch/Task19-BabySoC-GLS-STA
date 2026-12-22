#!/bin/bash

set -euo pipefail

LIB_DIR="$HOME/open_pdks/sky130/sky130A/libs.ref/sky130_fd_sc_hd/lib"
STA="$HOME/OpenSTA-new/build/sta"

mkdir -p task19/reports/reference

export SDC_FILE="task19/scripts/reference.sdc"

for lib in "$LIB_DIR"/sky130_fd_sc_hd__*.lib
do
    corner=$(basename "$lib" .lib)
    corner=${corner#sky130_fd_sc_hd__}

    echo "Running reference STA: $corner"

    export CORNER_LIB="$lib"

    "$STA" -exit task19/scripts/run_sta.tcl \
    > "task19/reports/reference/${corner}.txt" 2>&1

    if grep -q '^Error:' "task19/reports/reference/${corner}.txt"; then
        echo "ERROR in $corner - check report"
        exit 1
    fi

    echo "Completed: $corner"
done

echo "Reference STA completed."

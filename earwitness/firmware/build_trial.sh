#!/bin/zsh
# Trial build of the Earwitness compact firmware cut. Needs an NCS v3.3.0 toolchain (NCS_TOOLCHAIN); sources and build dirs live under earwitness/firmware.
# usage: build_trial.sh <name> <board> [cmake args...]
set -u
NAME=$1; BOARD=$2; shift 2; ARGS=("$@")
: ${NCS_TOOLCHAIN:?set NCS_TOOLCHAIN to the folder holding ncs-v3.3.0, zephyr-sdk-0.17.0 and venv}
T=$NCS_TOOLCHAIN; N=$T/ncs-v3.3.0; F=${0:A:h}
set --
source $T/venv/bin/activate
export ZEPHYR_SDK_INSTALL_DIR=$T/zephyr-sdk-0.17.0 ZEPHYR_TOOLCHAIN_VARIANT=zephyr
source $N/zephyr/zephyr-env.sh
export ZEPHYR_EXTRA_MODULES=$F/src
cd $F/src
west build --pristine --build-dir $F/build-$NAME --board $BOARD applications/clip -- "${ARGS[@]}" > $F/build-$NAME.log 2>&1
echo "exit $? $NAME"

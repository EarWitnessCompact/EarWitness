#!/bin/bash
# Rebuild the Demi trial firmware exactly as in the 2026-12-21 verification.
# Assumes a Linux x86_64 host with git, python3 (3.12), cmake, ninja, dtc.
# WORK: a scratch directory outside the repository (about 6 GB).
set -euo pipefail
WORK=${WORK:-$HOME/demi-work}
REPO=$(cd "$(dirname "$0")/../../.." && pwd)        # demi-clip checkout
mkdir -p "$WORK" && cd "$WORK"

# 1. Python env + west
[ -d venv ] || python3 -m venv venv
. venv/bin/activate
pip install -q west

# 2. Zephyr SDK 0.17.0 (arm-zephyr-eabi only)
if [ ! -d zephyr-sdk-0.17.0 ]; then
  curl -sSL -o sdk.tar.xz https://github.com/zephyrproject-rtos/sdk-ng/releases/download/v0.17.0/zephyr-sdk-0.17.0_linux-x86_64_minimal.tar.xz
  tar xf sdk.tar.xz && rm sdk.tar.xz
  (cd zephyr-sdk-0.17.0 && ./setup.sh -t arm-zephyr-eabi -c)
fi

# 3. nRF Connect SDK v3.3.0
if [ ! -d ncs ]; then
  west init -m https://github.com/nrfconnect/sdk-nrf --mr v3.3.0 ncs
  (cd ncs && west update --narrow -o=--depth=1 && pip install -q -r zephyr/scripts/requirements.txt -r nrf/scripts/requirements.txt -r bootloader/mcuboot/scripts/requirements.txt)
fi

# 4. upstream Clip firmware at ea4e9f2 + the Demi feature-cut patch
if [ ! -d clipdemi ]; then
  git clone https://github.com/Seeed-Studio/reSpeaker_Clip.git clipdemi
  git -C clipdemi checkout ea4e9f2
  git -C clipdemi apply "$REPO/demi/firmware/patches/demi-feature-cut.patch"
  # the upstream MCUboot patches (0001-0005) go into the NCS mcuboot tree
  for p in clipdemi/patches/mcuboot/000*.patch; do git -C ncs/bootloader/mcuboot apply "$PWD/$p"; done
fi

# 5. build (sysbuild: mcuboot + app + ipc_radio)
cd ncs
export ZEPHYR_SDK_INSTALL_DIR=$WORK/zephyr-sdk-0.17.0 ZEPHYR_TOOLCHAIN_VARIANT=zephyr
source zephyr/zephyr-env.sh
export ZEPHYR_EXTRA_MODULES=$WORK/clipdemi
west build --pristine=always --build-dir "$WORK/build-demi" -b clip/nrf5340/cpuapp \
  "$WORK/clipdemi/applications/clip" -- \
  -DEXTRA_CONF_FILE="$REPO/demi/firmware/trial_demi.conf" \
  -DEXTRA_DTC_OVERLAY_FILE="$REPO/demi/firmware/trial_demi.overlay" \
  -Dmcuboot_EXTRA_CONF_FILE="$REPO/demi/firmware/mcuboot_demi.conf" \
  -Dmcuboot_EXTRA_DTC_OVERLAY_FILE="$REPO/demi/firmware/mcuboot_demi.overlay" 2>&1 | tee "$WORK/build-demi.log" | tail -5

# 6. pin map check from the generated devicetrees
cd "$REPO/demi/verification_20261221"
python3 scripts/fw_pinmap.py "$WORK/ncs/zephyr" "$WORK/build-demi/clip/zephyr/edt.pickle" "$WORK/build-demi/mcuboot/zephyr/edt.pickle"

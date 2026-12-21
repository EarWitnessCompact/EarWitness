#!/bin/bash
# Rebuild the Earwitness compact trial firmware exactly as in the 2026-12-21 verification.
# Assumes a Linux x86_64 host with git, python3 (3.12), cmake, ninja, dtc.
# WORK: a scratch directory outside the repository (about 6 GB).
set -euo pipefail
WORK=${WORK:-$HOME/earwitness-work}
REPO=$(cd "$(dirname "$0")/../../.." && pwd)        # repository checkout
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

# 4. upstream Clip firmware at ea4e9f2 + the Earwitness compact feature-cut patch
if [ ! -d clip-earwitness ]; then
  git clone https://github.com/Seeed-Studio/reSpeaker_Clip.git clip-earwitness
  git -C clip-earwitness checkout ea4e9f2
  git -C clip-earwitness apply "$REPO/earwitness/firmware/patches/earwitness-feature-cut.patch"
  # the upstream MCUboot patches (0001-0005) go into the NCS mcuboot tree
  for p in clip-earwitness/patches/mcuboot/000*.patch; do git -C ncs/bootloader/mcuboot apply "$PWD/$p"; done
fi

# 5. build (sysbuild: mcuboot + app + ipc_radio)
cd ncs
export ZEPHYR_SDK_INSTALL_DIR=$WORK/zephyr-sdk-0.17.0 ZEPHYR_TOOLCHAIN_VARIANT=zephyr
source zephyr/zephyr-env.sh
export ZEPHYR_EXTRA_MODULES=$WORK/clip-earwitness
west build --pristine=always --build-dir "$WORK/build-earwitness" -b clip/nrf5340/cpuapp \
  "$WORK/clip-earwitness/applications/clip" -- \
  -DEXTRA_CONF_FILE="$REPO/earwitness/firmware/trial_earwitness.conf" \
  -DEXTRA_DTC_OVERLAY_FILE="$REPO/earwitness/firmware/trial_earwitness.overlay" \
  -Dmcuboot_EXTRA_CONF_FILE="$REPO/earwitness/firmware/mcuboot_earwitness.conf" \
  -Dmcuboot_EXTRA_DTC_OVERLAY_FILE="$REPO/earwitness/firmware/mcuboot_earwitness.overlay" 2>&1 | tee "$WORK/build-earwitness.log" | tail -5

# 6. pin map check from the generated devicetrees
cd "$REPO/earwitness/verification_20261221"
python3 scripts/fw_pinmap.py "$WORK/ncs/zephyr" "$WORK/build-earwitness/clip/zephyr/edt.pickle" "$WORK/build-earwitness/mcuboot/zephyr/edt.pickle"

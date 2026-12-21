## /home/user/work/build-earwitness/clip/zephyr/edt.pickle
| pin | Earwitness compact net | firmware use |
|---|---|---|
| P0.00 | XL1 | — |
| P0.01 | XL2 | — |
| P0.04 | VBAT_SENSE | — |
| P0.06 | SD_SCK_MCU | /soc/peripheral@50000000/spi@a000 [default] SPIM_SCK<br>/soc/peripheral@50000000/spi@a000 [sleep] SPIM_SCK lowpower |
| P0.07 | SD_MISO | /soc/peripheral@50000000/spi@a000 [default] SPIM_MISO<br>/soc/peripheral@50000000/spi@a000 [sleep] SPIM_MISO lowpower |
| P0.08 | SD_MOSI | /soc/peripheral@50000000/spi@a000 [default] SPIM_MOSI<br>/soc/peripheral@50000000/spi@a000 [sleep] SPIM_MOSI lowpower |
| P0.09 | SD_CS | /soc/peripheral@50000000/spi@a000 cs-gpios flags=0x1 |
| P0.19 | NOR_WP | /soc/peripheral@50000000/spi@c000/py25q64h@0 wp-gpios flags=0x1 |
| P0.20 | NOR_CS | /soc/peripheral@50000000/spi@c000 cs-gpios flags=0x1 |
| P0.21 | NOR_HOLD | /soc/peripheral@50000000/spi@c000/py25q64h@0 hold-gpios flags=0x1 |
| P0.22 | NOR_SCK | /soc/peripheral@50000000/spi@c000 [default] SPIM_SCK<br>/soc/peripheral@50000000/spi@c000 [sleep] SPIM_SCK lowpower |
| P0.23 | NOR_MISO | /soc/peripheral@50000000/spi@c000 [default] SPIM_MISO<br>/soc/peripheral@50000000/spi@c000 [sleep] SPIM_MISO lowpower |
| P0.24 | NOR_MOSI | /soc/peripheral@50000000/spi@c000 [default] SPIM_MOSI<br>/soc/peripheral@50000000/spi@c000 [sleep] SPIM_MOSI lowpower |
| P0.26 | CHG_N | /zephyr,user chg-gpios flags=0x11 |
| P0.27 | EN_FLASH | /regulator-flash enable-gpios flags=0x0 |
| P1.04 | UART_RX | /soc/peripheral@50000000/uart@8000 [default] UART_RX<br>/soc/peripheral@50000000/uart@8000 [sleep] UART_RX lowpower |
| P1.05 | UART_TX | /soc/peripheral@50000000/uart@8000 [default] UART_TX<br>/soc/peripheral@50000000/uart@8000 [sleep] UART_TX lowpower |
| P1.06 | LED_G | — |
| P1.07 | EN_SD | /regulator-sd enable-gpios flags=0x0 |
| P1.08 | LED_R | — |
| P1.10 | PDM_CLK | /soc/peripheral@50000000/pdm@26000 [default] PDM_CLK |
| P1.11 | PDM_DIN | /soc/peripheral@50000000/pdm@26000 [default] PDM_DIN |
| P1.14 | EN_MIC | /regulator-mic enable-gpios flags=0x0 |
| P1.15 | BTN | /button gpios flags=0x11 |

## /home/user/work/build-earwitness/mcuboot/zephyr/edt.pickle
| pin | Earwitness compact net | firmware use |
|---|---|---|
| P0.00 | XL1 | — |
| P0.01 | XL2 | — |
| P0.04 | VBAT_SENSE | /soc/peripheral@50000000/i2c@9000 [default] TWIM_SDA<br>/soc/peripheral@50000000/i2c@9000 [sleep] TWIM_SDA lowpower |
| P0.05 | (not connected) | /soc/peripheral@50000000/i2c@9000 [default] TWIM_SCL<br>/soc/peripheral@50000000/i2c@9000 [sleep] TWIM_SCL lowpower |
| P0.06 | SD_SCK_MCU | /soc/peripheral@50000000/spi@a000 [default] SPIM_SCK<br>/soc/peripheral@50000000/spi@a000 [sleep] SPIM_SCK lowpower |
| P0.07 | SD_MISO | /soc/peripheral@50000000/spi@a000 [default] SPIM_MISO<br>/soc/peripheral@50000000/spi@a000 [sleep] SPIM_MISO lowpower |
| P0.08 | SD_MOSI | /soc/peripheral@50000000/spi@a000 [default] SPIM_MOSI<br>/soc/peripheral@50000000/spi@a000 [sleep] SPIM_MOSI lowpower |
| P0.09 | SD_CS | /soc/peripheral@50000000/spi@a000 cs-gpios flags=0x1 |
| P0.10 | (not connected) | /soc/peripheral@50000000/i2c@9000/pmic@6b host-int-gpios flags=0x0 |
| P0.19 | NOR_WP | /soc/peripheral@50000000/spi@c000/py25q64h@0 wp-gpios flags=0x1 |
| P0.20 | NOR_CS | /soc/peripheral@50000000/spi@c000 cs-gpios flags=0x1 |
| P0.21 | NOR_HOLD | /soc/peripheral@50000000/spi@c000/py25q64h@0 hold-gpios flags=0x1 |
| P0.22 | NOR_SCK | /soc/peripheral@50000000/spi@c000 [default] SPIM_SCK<br>/soc/peripheral@50000000/spi@c000 [sleep] SPIM_SCK lowpower |
| P0.23 | NOR_MISO | /soc/peripheral@50000000/spi@c000 [default] SPIM_MISO<br>/soc/peripheral@50000000/spi@c000 [sleep] SPIM_MISO lowpower |
| P0.24 | NOR_MOSI | /soc/peripheral@50000000/spi@c000 [default] SPIM_MOSI<br>/soc/peripheral@50000000/spi@c000 [sleep] SPIM_MOSI lowpower |
| P0.25 | (not connected) | /coex status0-gpios flags=0x0 |
| P0.26 | CHG_N | — |
| P0.27 | EN_FLASH | /regulator-flash enable-gpios flags=0x0 |
| P0.28 | (not connected) | /coex req-gpios flags=0x0 |
| P0.30 | (not connected) | /coex swctrl1-gpios flags=0x0 |
| P0.31 | (not connected) | /coex grant-gpios flags=0x21 |
| P1.02 | (not connected) | /soc/peripheral@50000000/i2c@b000 [default] TWIM_SDA<br>/soc/peripheral@50000000/i2c@b000 [sleep] TWIM_SDA lowpower |
| P1.03 | (not connected) | /soc/peripheral@50000000/i2c@b000 [default] TWIM_SCL<br>/soc/peripheral@50000000/i2c@b000 [sleep] TWIM_SCL lowpower |
| P1.04 | UART_RX | — |
| P1.05 | UART_TX | — |
| P1.06 | LED_G | — |
| P1.07 | EN_SD | — |
| P1.08 | LED_R | /regulator-oled enable-gpios flags=0x0 |
| P1.09 | (not connected) | /soc/peripheral@50000000/i2c@b000/oled@3c reset-gpios flags=0x1 |
| P1.10 | PDM_CLK | — |
| P1.11 | PDM_DIN | — |
| P1.14 | EN_MIC | — |
| P1.15 | BTN | /button gpios flags=0x11 |


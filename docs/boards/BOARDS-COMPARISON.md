# AIF254-4 vs MIMXRT1180-EVK comparison

This page compares the **AIF254-4** custom board (target) with the **NXP MIMXRT1180-EVK Rev C4** (reference). Both boards use the same MCU, MIMXRT1189CVM8C in the 289-ball BGA. This page compares them pad by pad. It covers the subsystems that are on both boards. Use it when you port EVK firmware or SDK board support to the AIF254-4.

Board pages:

- [AIF254-4.md](AIF254-4.md): the target board. MCU = **U9**.
- [MIMXRT1180-EVK.md](MIMXRT1180-EVK.md): the reference board. MCU = **U6**.

Sources: the two board pages, `boards/aif254-4/board.yml`, `boards/mimxrt1180_evk/board.yml`, and netlists exported with `kicad-cli sch export netlist` from `hw_reference/AIF254-4/AIF254-4.kicad_sch` and `hw_reference/MIMXRT1180-EVK/MIMXRT1180-EVK.kicad_sch` (2026-12-08). The MCUXpresso SDK workspace is not in the repository. SDK file contents are therefore "not determined" here, except where [AIF254-4 firmware support](AIF254-4.md#firmware-support) records them. "Not determined" means that the sources do not give the fact.

## Quick lookup

| Question | Answer | Details |
|---|---|---|
| Can an EVK image run on the AIF254-4? | **No.** The EVK CM7 pin mux drives GPIO_AD_27, which is ADC_MCLK on the AIF254-4 (F1). Other EVK functions drive ADC and sensor pads | [Pad conflicts](#pad-level-comparison) |
| Pads that EVK firmware must never drive on the AIF254-4 | GPIO_AD_27 (M16), GPIO_AD_34 (J15), GPIO_AON_04 (B4), GPIO_AON_10 (B5, low), GPIO_AD_16/17 (N17/M17) during PHY reset | [Harmful pads](#harmful-pads) |
| Same boot flash? | Yes. W25Q128JW, 1.8 V, FlexSPI1 port A, 4-bit, same pads. The EVK FCB applies | [FlexSPI NOR](#flexspi-nor-flash) |
| Same console? | Yes. LPUART1 on GPIO_AON_08 (TX) / GPIO_AON_09 (RX) | [Console](#console-uart) |
| Same debug pads? | SWD yes (GPIO_AON_13/14, SWO GPIO_AON_11). JTAG TDI (GPIO_AON_12) only on the EVK | [Debug](#debug) |
| Same boot-mode pads and levels? | Yes. Same circuit. The switch position numbers are in a different order | [Boot mode](#boot-mode) |
| Same Ethernet PHY wiring? | Yes, for the RMII ports. AIF PHY0 = EVK PHY0 (U121), AIF PHY1 = EVK PHY4 (U123). Same pads, same straps, addresses 2 and 3 | [EtherCAT / Ethernet](#ethercat-and-ethernet) |
| Same I2C EEPROM? | Same pads (GPIO_AD_18/19) and same address bits (A2..A0 = 000). Size differs: 24LC128 vs 24LC32A | [EEPROM](#i2c-eeprom) |
| What must the AIF254-4 override? | CM7 pin mux (done), CM33 `hardware_init.c`/`app.h` for direct ROM boot (done), LED definitions (done). Later: ECAT/ENET pin mux, PHY reset pads, ADC and sensor pads | [SDK reuse](#sdk-board-support-reuse) |

## Summary matrix

Status: **same** = same parts and pads; **compatible** = different parts or circuit, same firmware view; **different** = firmware must change.

| Subsystem | AIF254-4 | MIMXRT1180-EVK | Status | Firmware impact |
|---|---|---|---|---|
| MCU | U9 MIMXRT1189CVM8C, LFBGA-289 | U6 MIMXRT1189CVM8C, BGA289 | same | None. AIF symbol error on GPIO_B2_05 (F9), pad unused |
| Main 3.3 V | +3.3V from U203 buck (12 V EtherCAT P input), always on | SENSOR_3V3 from U1 buck (5 V input), enabled by PMIC_ON_REQ | different | PMIC_ON_REQ does not switch power on the AIF254-4 |
| 1.8 V rail | +1.8V from U204 LDO (from +3.3V) | VDD_1V8 from U4 LDO (from SENSOR_3V3) | compatible | None |
| NVCC bank voltages | See [table](#io-bank-voltages) | See [table](#io-bank-voltages) | same (NVCC_SD1: 3.3 V fixed vs 3.3/1.8 V switchable) | None for the used banks |
| Internal DCDC | DCDC_MODE 4.7k to GND, DCDC_PSWITCH 30k up, 4.7 µH | Same values | same | EVK DCDC setup reusable |
| 24 MHz crystal | Y4, C77/C78 10 pF | Y2, C74/C75 4.7 pF | compatible | Same frequency. EVK `clock_config` reusable |
| 32.768 kHz crystal | Y3, C55/C56 12 pF | Y1, C37/C38 18 pF **DNP** | compatible | None determined |
| Reset (POR_B) | SW2 direct; J1 pin 10 through CR1; no fitted pull-up | SW3 through U361A/J90; MCU-Link; R2102 100k pull-up | different | Never drive GPIO_AON_10 low on the AIF254-4 |
| Boot mode | SW1 3-way, BOOT_MODE0..2 on GPIO_AON_00..02 | SW5 4-way, same pads | same circuit, different switch order | None. Flash boot measured on the AIF254-4 (F5) |
| Debug | J1 Tag-Connect TC2050, SWD + SWO; J-Link | J37 20-pin JTAG/SWD; on-board MCU-Link (U55) | compatible (SWD) | SWD only on the AIF254-4 |
| Console | LPUART1, J1 pins 8/7, 115200 (verified) | LPUART1 to MCU-Link VCOM | same pads | EVK debug console setup reusable |
| FlexSPI NOR | U8 W25Q128JWSIQ, direct | U12 W25Q128JWSIQ, through TMUX136 U69..U71 | same device and pads | EVK FCB, flash layout and MCUboot reusable |
| Second flash | U13 footprint on the same nets, DNP | U10 on port B, U11 octal (links DNP) | different | Use port A only (already the project layout) |
| I2C EEPROM | U7 24LC128, GPIO_AD_18/19 | U48 24LC32A, GPIO_AD_18/19 | compatible | Same address. Set the capacity in the driver |
| Ethernet PHYs | U1, U2 RTL8201FI-VC-CG, RMII | U121, U123 RTL8201FI-VC-CG (RMII) + 3× RTL8211FDI (RGMII) | same for the two RMII ports | RMII pad mux and PHY addresses reusable |
| EtherCAT wiring | RMII on GPIO_EMC_B2_05..20; MII option links DNP | ECAT documented as use case 2: MII with rework | different | EVK ECAT pin mux and reset pads do not apply as is |
| MDIO | GPIO_AD_30 MDC, GPIO_AD_31 MDIO | Same pads, 5 PHYs on the bus | same | Same bus, fewer PHYs |
| USB | USB1 on USB-C J5, VBUS sense only, CC not connected | USB1 + USB2 OTG micro-AB, VBUS switches, ID pins | different | USB1 device only on the AIF254-4 |
| User LEDs | DL1/DL4/DL5/DL2 on GPIO_EMC_B1_41/40, B2_01, B1_39 | D6/D7 on GPIO_AD_27/26 | different | Board LED definitions must be overridden (done) |
| Buttons | SW2 reset only | SW2/SW3/SW4/SW7/SW8 | different | No GPIO button on the AIF254-4 |
| ADC / SAI / SINC pads | External AD7767 on GPIO_AON_04, 15..19, GPIO_AD_27, 34 | SAI1, LPSPI1, LPI2C2, SINC2 on some of the same pads | different | Conflicts, see [pad table](#pad-level-comparison) |

## IO bank voltages

| Supply pin (balls) | AIF254-4 | EVK (default) | Same? |
|---|---|---|---|
| NVCC_AON (F7) | +3.3V | SENSOR_3V3, 3.3 V | yes |
| NVCC_GPIO_AD (L12, M11) | +3.3V | SENSOR_3V3, 3.3 V | yes |
| NVCC_EMC1 (J5, J6, K5) | +3.3V | SENSOR_3V3, 3.3 V | yes |
| NVCC_EMC2 (N6, N7) | +3.3V | SENSOR_3V3, 3.3 V | yes |
| NVCC_GPIO1 (D11, E11) | +1.8V | VDD_1V8, 1.8 V | yes |
| NVCC_GPIO2 (F9, F10) | +1.8V | FLASH_VCC (from VDD_1V8 via L2), 1.8 V | yes |
| NVCC_SD1 (C13) | NVCC_SD_3.3V (FB4 from +3.3V), fixed | NVCC_SD from U5, 3.3 V default, 1.8 V by GPIO_AD_34 | yes at default. Do not use the EVK SD voltage switch |
| NVCC_SD2 (H12, H13) | +1.8V | FLASH_VCC, 1.8 V | yes |
| DCDC_IN (M5..M8, L7) | +3.3V | MCU_DCDC_IN via J12 from SENSOR_3V3 | yes |
| VDD_SOC (H8..H10, J8..J10, K10) | DCDC output via L13 4.7 µH | DCDC output via L5 4.7 µH and J14 | yes |
| VDD_AON_IN (U14) | +3.3V | SENSOR_3V3 via J9 | yes |
| VDD_BBSM_IN (U12) | +3.3V (main rail) | VDD_BBSM_3V3 from always-on LDO U3 via D8/J6 | different source |
| VDDA_ADC_3P3 (J14) | FB3 from +3.3V | switched by U312 | compatible |
| VDDA_1P8_IN, VDDA_ADC_1P8 (M12, J13) | VDD_AON_ANA | ADC_1V8_IN, J11 default 2-3 = VDD_AON_ANA | yes |
| ADC_VREFH (H16) | R77 10k to GND | C46 0.22 µF; J10 open = internal VREF | **different**: AIF internal ADC not usable (F14) |
| VDD_USB_3P3 (G12) / VDD_USB_1P8 (B17) | +3.3V / +1.8V | L8 from SENSOR_3V3 / L7 from VDD_1V8 | yes |
| VDDA_1P0 (N11) | unconnected | own net, decoupling (EVK page) | see F14 |
| TEST_MODE (T11) | GND | GND | yes |

Details: [AIF power tree](AIF254-4.md#power-tree), [AIF IO bank voltages](AIF254-4.md#mcu-supply-pins-and-io-bank-voltages), [EVK MCU supply banks](MIMXRT1180-EVK.md#mcu-supply-banks), [EVK DCDC](MIMXRT1180-EVK.md#dcdc-configuration-u6).

## Subsystem comparison

### Power and DCDC

| Item | AIF254-4 | EVK |
|---|---|---|
| Input | 12 V on EtherCAT P J3 (12V_SYS via D11). USB VBUS does not power the board | 5 V jack J2, or USB VBUS, selected by J1 |
| 3.3 V | U203 MAX20077 buck, EN pulled to supply; R92 to PMIC_ON_REQ DNP | U1 MP2143DJ buck, EN = PMIC_ON_REQ (R15) and U2 voltage monitor |
| 1.8 V | U204 MAX38912 LDO from +3.3V | U4 AMS1117-1.8 from SENSOR_3V3 |
| PMIC_ON_REQ (U9) | R75 100k to VDD_BBSM, no load | R44 100k to NVCC_BBSM, drives U1 EN |
| PMIC_STBY_REQ (T9) | TP1 only | TP8 only |
| DCDC_MODE (L6) | R76 4.7k to GND | R55 4.7k to GND (R53 up DNP) |
| DCDC_PSWITCH (L5) | R78 30k to +3.3V, C73 220 nF (R85 to GND DNP) | R56 30k to MCU_DCDC_IN (R57 to GND DNP) |
| DCDC_1P8 (M4) | net VDD_1.8V, C74 only | J77 to DCDC_1V8_OUT, only load L6 is DNP |

- **Firmware impact.** The DCDC straps are the same. The EVK DCDC setup in the SDK applies. A low-power mode that turns off the main 3.3 V with PMIC_ON_REQ works on the EVK only. On the AIF254-4 the board stays powered.

### Clocks

| Item | AIF254-4 | EVK |
|---|---|---|
| 24 MHz | Y4 ABM8G-24.000MHZ on XTALI (U16) / XTALO (T16), C77/C78 10 pF | Y2 24 MHz on the same balls, C74/C75 4.7 pF, R62 1 MΩ DNP |
| 32.768 kHz | Y3 NX3215SA on RTC_XTALI (T13) / RTC_XTALO (U13), C55/C56 12 pF | Y1 on the same balls, C37/C38 18 pF DNP |
| CLK1_P/N (U15/T15) | unconnected | TP10/TP11 |
| PHY clocks | Y1, Y2 25 MHz crystals per PHY | X4, X6 25 MHz per PHY. MCU clock-out options to the PHYs are DNP |

- **Firmware impact.** Same frequencies. The EVK `clock_config` applies. The load capacitors differ; no firmware setting for them is determined.

### Reset

| Item | AIF254-4 | EVK |
|---|---|---|
| POR_B (T10) net | MCU_PORB: SW2, C57 100 nF, TP32, CR1 | POR_PIN_RST_B: U361 open-drain outputs via J88..J92, D26 to J37.15, R2102 100k to VDD_1V8 |
| External pull-up | None (R97 DNP), see F17 | R2102 100k to VDD_1V8 |
| Reset button | SW2 to GND, direct | SW3 "POWER RESET" through U361A and J90 (default 1-2). SW7 open by default (A12) |
| Probe reset | J1 pin 10 SWD_RST: also GPIO_AON_10, then CR1 to POR_B | MCU-Link TRG_RST through U361C/J91; J37.15 through D26 |
| Watchdog to POR_B | none | EWM_OUT_B (GPIO_B2_02) through J89, open by default |

- **Firmware impact.** On the AIF254-4, GPIO_AON_10 connects to POR_B through CR1. A low level on GPIO_AON_10 pulls POR_B low. Keep GPIO_AON_10 as an input. On the EVK, GPIO_AON_10 is JTAG_NTRST only.

### Boot mode

Both boards: BOOT_MODE0/1/2 = GPIO_AON_00 (F8) / GPIO_AON_01 (B7) / GPIO_AON_02 (B6). Same circuit: 4.7k series resistor to the pad, 100k pull-down (OFF = 0), switch ON through 1k to 3.3 V (= 1). TEST_MODE = GND on both.

| BOOT_MODE[2:0] for FlexSPI NOR = 100 | AIF254-4 SW1 | EVK SW5 |
|---|---|---|
| BOOT_MODE2 = 1 | switch 3 ON | position 2 ON |
| BOOT_MODE1 = 0 | switch 2 OFF | position 3 OFF |
| BOOT_MODE0 = 0 | switch 1 OFF | position 4 OFF |
| Unused | — | position 1 (not connected) |
| Other options | R3/R4/R6 hard-wire to +3.3V, DNP | ISP control J102..J104 from MCU-Link, open by default |

- The AIF254-4 boots from the NOR as delivered (F5). The EVK default switch setting is not determined (A13).
- The boot-mode table is on the [EVK page](MIMXRT1180-EVK.md#boot-mode). It applies to both boards (same MCU).

### Debug

| Signal | Pad (ball) | AIF254-4 J1 (TC2050) | EVK J37 (2x10) |
|---|---|---|---|
| SWDIO / TMS | GPIO_AON_14 (B2) | pin 2 | pin 7, also MCU-Link via U60 |
| SWCLK / TCK | GPIO_AON_13 (A2) | pin 4 | pin 9, also MCU-Link |
| SWO / TDO | GPIO_AON_11 (A4) | pin 6 | pin 13, also MCU-Link |
| TDI | GPIO_AON_12 (A3) | **not connected** | pin 5 |
| GPIO_AON_10 (B5) | — | pin 10 SWD_RST (and POR_B via CR1) | pin 3 JTAG_NTRST |
| Reset | POR_B (T10) | pin 10 via CR1 | pin 15 via D26 |
| VTref | — | pin 1 = +3.3V | pin 1 = JTAG_VREF (R718 100 Ω to SENSOR_3V3) |
| Probe | — | external SEGGER J-Link (ADR-0017) | on-board MCU-Link U55 (JP5 open), or external on J37 |

- **Firmware impact.** SWD and SWO work the same way. 4-wire JTAG is not available on the AIF254-4.

### Console UART

| Signal | Pad (ball) | AIF254-4 | EVK |
|---|---|---|---|
| LPUART1_TXD | GPIO_AON_08 (B1) | J1 pin 8 | R74, R1076, U61 to MCU-Link VCOM; also J70.4, J39.B2 (A5) |
| LPUART1_RXD | GPIO_AON_09 (A5) | J1 pin 7 | R76, R848, U61 from MCU-Link; also J70.3, J39.B1 |
| Level | — | 3.3 V (NVCC_AON) | 3.3 V (NVCC_AON) |
| Host side | — | external 3.3-V USB-UART | MCU-Link USB J53 |
| Baud | — | 115200 (verified on the board) | not stated on the EVK page |

- **Firmware impact.** None. The EVK debug-console setup is reusable.

### FlexSPI NOR flash

| Signal | Pad (ball) | AIF254-4 U8 W25Q128JWSIQ | EVK U12 W25Q128JWSIQ (via U69..U71) |
|---|---|---|---|
| FLEXSPI1_A_SCLK | GPIO_B2_08 (A7) | U8.6, TP20 | U69 COM2 to U12.6, TP67 |
| FLEXSPI1_A_SS0_B | GPIO_B2_09 (D10) | U8.1, R69 4.7k to +1.8V | U69 COM1 to U12.1, R290 10k to FLASH_VCC |
| FLEXSPI1_A_DATA00 | GPIO_B2_10 (A10) | U8.5 | U70 to U12.5 |
| FLEXSPI1_A_DATA01 | GPIO_B2_11 (B9) | U8.2 | U70 to U12.2 |
| FLEXSPI1_A_DATA02 | GPIO_B2_12 (A8) | U8.3 (IO2/~WP), no pull-up | U71 to U12.3, R292 pull-up DNP |
| FLEXSPI1_A_DATA03 | GPIO_B2_13 (B8) | U8.7 (IO3/~RESET), no pull-up | U71 to U12.7, R291 pull-up DNP |
| FLEXSPI1_A_DQS | GPIO_B2_07 (A6) | TP24 only (F3) | TP68 only; U11 DQS link R298 DNP |
| FLEXSPI1_A_DATA04..07 | GPIO_B2_03..06 | unconnected | U11 octal DQ4..7 via fitted R117..R123 (A1) |
| Supply | — | +1.8V | FLASH_VCC 1.8 V |
| Selection | — | direct | J75 = 2-3 and J59 = 2-3 select U12 |
| Second device | — | U13 W25Q128JWPIQ, same nets, DNP | U10 on port B (GPIO_SD_B2_06..11); U11 octal, CS/CLK/DQS DNP |

- **Same device, port, pads and DQS handling.** The EVK FCB (133 MHz, read strobe looped back from the DQS pad, 16 MiB) applies unchanged. See [AIF NOR](AIF254-4.md#serial-nor-flash-u8) and [EVK FlexSPI](MIMXRT1180-EVK.md#flexspi1-nor-flash-sheet-9).
- Neither board has a pull-up on IO2/IO3 (A14). Firmware that uses 1-bit SPI must drive them.
- The EVK has analog switches in the path; the AIF254-4 does not. No firmware difference is determined.

### I2C EEPROM

| Item | AIF254-4 U7 | EVK U48 |
|---|---|---|
| Part | 24LC128-I/SN, 128 kbit | 24LC32A, 32 kbit |
| SCL / SDA | GPIO_AD_18 (K16) / GPIO_AD_19 (L13) | same pads (net names I3C2_SCL / I3C2_SDA) |
| Pull-ups | R67/R68 4.7k to +3.3V | R783, R798 (SCL) and R782, R801 (SDA) 4.7k to SENSOR_3V3; R776/R775 75k to VCC_I3C |
| Address pins | A0 via R100 4.7k to GND, A1 = A2 = GND | A0 via R803 4.7k to GND, A1 = A2 = GND |
| 7-bit address | 0x50 | 0x50 (PDF: 0xA0 write / 0xA1 read) |
| WP | GND | GND |
| Other bus devices | none | U46 LSM6DSOX, J47, J50, J51 |
| Controller instance | not determined | not determined (net name says I3C2) |

- **Firmware impact.** Same pads and address. Set the device size for the 24LC128. The page size is not in the KiCad data; see the datasheets.

### EtherCAT and Ethernet

Port mapping: **AIF PHY0 (U1, EtherCAT IN) = EVK PHY0 (U121, ENET0/ECAT0)**. **AIF PHY1 (U2, EtherCAT OUT) = EVK PHY4 (U123, ENET4/ECAT1)**.

| Item | AIF254-4 PHY0 / PHY1 | EVK PHY0 / PHY4 | Same? |
|---|---|---|---|
| PHY part | RTL8201FI-VC-CG / RTL8201FI-VC-CG | RTL8201FI-VC-CG / RTL8201FI-VC-CG | yes |
| Interface as built | RMII | RMII (EVK use case 1, default) | yes |
| PHY address | 2 / 3 | 2 / 3 | yes |
| LED0/PHYAD0 strap | 0 (R28) / 1 (R48) | 0 (R1112) / 1 (R1170) | yes |
| LED1/PHYAD1 strap | 1 (R25) / 1 (R46), also GPIO_AD_16 / GPIO_AD_17 | 1 (R1117) / 1 (R1172), also GPIO_AD_16 / GPIO_AD_17 (R2159/R2160) | yes |
| RXDV strap (RMII mode) | 1 (R36) / 1 (R55) | 1 (R1107) / 1 | yes |
| RXD3/CLK_CTL strap | 1 (R35) / 1 (R53) | 1 (R1105) / 1; EVK PDF: "REF_CLK Input mode: 1 (Default)" | yes |
| RXER/FXEN strap | 0 (R39) / 0 (R58) | 0 (R1109) / 0; "UTP mode" | yes |
| RXD1 strap | 0 (R30) / 0 (R51) | 0 (R1103) / 0 | yes |
| Pin 1 | R40 / R43 2.49k to GND | RSET, R1097 2.49k (PHY0) | yes (confirms F16: pin 1 is RSET) |
| Reset | GPIO_AD_25 (M15) R41 10k up / GPIO_AD_13 (N15) R42 10k up | GPIO_AD_25 R408 10k up / GPIO_AD_13 R295 47k up | yes |
| RXD2/INTB to MCU | GPIO_AD_24 (M13) / GPIO_AD_12 (P17), 4.7k up | GPIO_AD_24 (ENET0_INT_B) / GPIO_AD_12 (ENET4_INT_B) | yes |
| 25 MHz crystal | Y1 / Y2 | X4 / X6 | yes |
| MDC | GPIO_AD_30 (L17), R31/R44 1.5k up | GPIO_AD_30, R397/R1282 1k up | compatible |
| MDIO | GPIO_AD_31 (K17), R32/R45 1.5k up | GPIO_AD_31, R396/R1283 1.5k up | yes |
| Other PHYs on MDIO | none | U27 (addr 5), U29 (4), U34 (7), J134 | AIF bus is a subset |
| Line side | TR1..TR4 transformers, EtherCAT P connectors J3/J4, power extraction | RJ45 J28/J32 (integrated magnetics not determined), no PoE | different, no firmware impact |
| Link/activity LEDs | none (LED1 goes to the MCU only) | ECAT_LINK0/1 to J28.14 / J32.14 | different |
| ECAT SYNC0 / LEDs | ECAT_SYNC0 on GPIO_AD_33 (J16), TP25 only | ECAT_SYNC0/1, ACT0/1 LEDs on GPIO_B1_03/02/00/01 (A9) | different |

RMII data pads, identical on both boards:

| Pad (ball) | AIF254-4 PHY0 | EVK PHY0 | Pad (ball) | AIF254-4 PHY1 | EVK PHY4 |
|---|---|---|---|---|---|
| GPIO_EMC_B2_05 (T4) | TXD0 (U1.16) | TXD0 (U121.16) | GPIO_EMC_B2_13 (R6) | TXD0 (U2.16) | TXD0 (U123.16) |
| GPIO_EMC_B2_06 (T6) | TXD1 | TXD1 | GPIO_EMC_B2_14 (N8) | TXD1 | TXD1 |
| GPIO_EMC_B2_07 (T7) | TXEN | TXEN | GPIO_EMC_B2_15 (R4) | TXEN | TXEN |
| GPIO_EMC_B2_08 (U4) | TXC (U1.15) | TXC (ENET0_TX_REF_CLK) | GPIO_EMC_B2_16 (R7) | TXC (U2.15) | TXC (ENET4_TX_REF_CLK) |
| GPIO_EMC_B2_09 (U5) | RXD0 | RXD0 | GPIO_EMC_B2_17 (U7) | RXD0 | RXD0 |
| GPIO_EMC_B2_10 (U6) | RXD1 | RXD1 | GPIO_EMC_B2_18 (P8) | RXD1 | RXD1 |
| GPIO_EMC_B2_11 (P6) | CRS_DV | CRS_DV | GPIO_EMC_B2_19 (U8) | CRS_DV | CRS_DV |
| GPIO_EMC_B2_12 (R5) | RXER | RXER | GPIO_EMC_B2_20 (R8) | RXER | RXER |

MII option (not fitted on either board by default):

| Pad (ball) | AIF254-4 option (DNP) | EVK ECAT MII path (use case 2, DNP) |
|---|---|---|
| GPIO_EMC_B1_00 / 01 (H3 / H4) | R111 PHY0_TXD3 / R112 PHY0_TXD2 | ECAT0_TXD3 / TXD2 via U96 B side |
| GPIO_EMC_B1_02 / 03 / 04 (K2 / G3 / J4) | R113 PHY0_RXCLK / R114 RXD3 / R115 RXD2 | ECAT0_RXCLK / RXD3 / RXD2 via U97/U98 |
| GPIO_EMC_B1_11 (F2) | R116 PHY0_RX_DV | ECAT0_RX_DV via U101 |
| GPIO_EMC_B1_32 / 34 / 35 (J1 / L2 / L1) | R117 PHY1_RX_DV / R118 RXD2 / R119 RXD3 | ECAT1_RX_DV / RXD2 / RXD3 |
| GPIO_EMC_B1_36 / 37 / 38 (M1 / N1 / M2) | R120 PHY1_TXD3 / R121 TXD2 / R122 RXCLK | ECAT1_TXD3 / TXD2 / RXCLK |
| EVK ECAT0 TXD0/1, TXEN, TXC, RXD0/1 | on GPIO_EMC_B2_05..10 (RMII pads) | GPIO_EMC_B1_05..10 via U98..U101 |
| EVK ECAT1 RXD0/1, RXER, CRS, COL | RXD0/1, RXER on GPIO_EMC_B2_17/18/20; no CRS/COL option | GPIO_EMC_B1_30, 31, 33, 40, 41 |
| EVK ECAT reset | GPIO_AD_25 / GPIO_AD_13 | ECAT0_RST_B = GPIO_B2_01, ECAT1_RST_B = GPIO_AD_28 |

- **Firmware impact (ENET/NETC RMII).** The AIF254-4 uses exactly the EVK ENET0 and ENET4 RMII pads, straps and addresses. EVK RMII pin mux for these two ports and the RTL8201F driver at addresses 2 and 3 apply.
- **Firmware impact (EtherCAT).** The EVK page documents EtherCAT only as use case 2: MII, with resistor rework, on GPIO_EMC_B1 pads, resets on GPIO_B2_01 / GPIO_AD_28, and LEDs on GPIO_B1_00..03. None of this matches the AIF254-4 as built. Whether the MIMXRT1189 EtherCAT controller can use RMII on GPIO_EMC_B2_05..20, and whether GPIO_AD_33 has an ECAT SYNC0 function, is **not determined** from the KiCad data. Check the reference manual IOMUX before EtherCAT bring-up.
- Keep GPIO_AD_16/17 (and GPIO_AD_24/12) as inputs while the PHY resets are low, on both boards (F15, A11).

### USB

| Item | AIF254-4 | EVK |
|---|---|---|
| USB1 D+/D- | E17/E16 to U10 ESD, J5 USB-C | E17/E16 through L16 choke to J33 micro-AB, U38 ESD |
| USB1_VBUS (D17) | J5 VBUS | 5V_USB_OTG1, U37 VBUS switch |
| ID / power / over-current | none (GPIO_AD_09/10/11 unconnected) | GPIO_AD_09 ID, GPIO_AD_10 power (link DNP), GPIO_AD_11 OC |
| USB-C CC | not connected (F13) | — |
| USB2 | unconnected | J68 OTG2 |

- **Firmware impact.** USB1 device mode works on both. USB host and OTG examples need EVK pads that the AIF254-4 does not have.

### LEDs and buttons

| Item | AIF254-4 | EVK |
|---|---|---|
| User LED of the firmware | DL1 green, GPIO_EMC_B1_41 (R1), active high, direct drive | D6 green, GPIO_AD_27 (M16), active high, through Q7 |
| Other MCU LEDs | DL4 blue GPIO_EMC_B1_40 (N2), DL5 red GPIO_EMC_B2_01 (R2), DL2 yellow GPIO_EMC_B1_39 (P1) (F2) | D7 red GPIO_AD_26 (M14); ECAT LEDs D31..D35 on GPIO_B1_00..03 |
| GPIO button | none | SW8 on GPIO_AON_04 (B4) |
| ONOFF / WAKEUP | floating labels (F4) | SW2 / SW4 |

- **Firmware impact.** Different pads. The AIF254-4 defines its LED in `boards/aif254-4/include/aied_board.h`. The EVK LED pads are ADC_MCLK (GPIO_AD_27) and unconnected (GPIO_AD_26) on the AIF254-4.

### ADC, SAI, SINC and SPI pads

The AIF254-4 reads the load cell with an external AD7767 (U11) and MAX9939 PGA (U12). The EVK uses some of the same pads for SAI1, LPSPI1, LPI2C2, LPUART12 and SINC2. The MCU internal ADC is usable on the EVK (internal VREF) but not on the AIF254-4 (ADC_VREFH to GND, F14). See the [pad table](#pad-level-comparison) for each pad.

## Pad-level comparison

Every MCU signal pad that has a connection on both boards. Status: **same** = same function; **compatible** = no conflict when each board runs its own firmware, or when EVK firmware uses the pad as an input; **conflict** = EVK firmware can disturb an AIF function; **HARMFUL** = the EVK default or a common EVK function drives an AIF circuit in a way that breaks it. EVK function = default fitted path (EVK page pin table).

### Harmful pads

| Pad (ball) | AIF254-4 function | EVK function | Effect of EVK firmware on the AIF254-4 |
|---|---|---|---|
| **GPIO_AD_27 (M16)** | ADC_MCLK to U11.14 | USER_LED_CTL1, user LED D6 | The EVK LED toggle drives the ADC master clock (F1) |
| **GPIO_AD_34 (J15)** | ADC_nSYNC to U11.7 ~SYNC/PD | SD1_VSELECT (output), BT_UART10_CTS | SD firmware drives the AD7767 sync / power-down input |
| **GPIO_AON_04 (B4)** | ADC_nDRDY, output of U11.12 | LPSPI1_SCK (output), GPIO_BUTTON SW8, HP_DET_B | LPSPI1 firmware drives against the ADC output |
| **GPIO_AON_10 (B5)** | SWD_RST; CR1 to POR_B | JTAG_NTRST | A low output resets the MCU through CR1 |
| **GPIO_AD_16 / 17 (N17 / M17)** | PHYAD1 strap of U1 / U2 | PHYAD1 strap of U121 / U123; also BT_RST#, WL_RST#, SPDIF_OUT | M.2 or SPDIF firmware drives the strap; PHY address changes if done during PHY reset (F15, A11) |

### Signal pads

| Pad | Ball | AIF254-4 function | EVK function | Status |
|---|---|---|---|---|
| GPIO_AON_00 | F8 | BOOT_MODE0 | BOOT_MODE[0] | same |
| GPIO_AON_01 | B7 | BOOT_MODE1 | BOOT_MODE[1] | same |
| GPIO_AON_02 | B6 | BOOT_MODE2 | BOOT_MODE[2] | same |
| GPIO_AON_04 | B4 | ADC_nDRDY (input from U11) | LPSPI1_SCK, GPIO_BUTTON, HP_DET_B | **HARMFUL** if LPSPI1 is used; compatible as input |
| GPIO_AON_08 | B1 | LPUART1 TX, J1.8 | LPUART1 TX, MCU-Link VCOM | same |
| GPIO_AON_09 | A5 | LPUART1 RX, J1.7 | LPUART1 RX, MCU-Link VCOM | same |
| GPIO_AON_10 | B5 | SWD_RST, CR1 to POR_B | JTAG_NTRST | **HARMFUL** if driven low |
| GPIO_AON_11 | A4 | SWO | JTAG_TDO / SWO | same |
| GPIO_AON_13 | A2 | SWCLK | JTAG_TCK / SWCLK | same |
| GPIO_AON_14 | B2 | SWDIO | JTAG_TMS / SWDIO | same |
| GPIO_AON_15 | B3 | SPI CS1, PGA U12 ~CS | LPI2C2_SDA (codec, accelerometer) | conflict: I2C traffic toggles the PGA chip select |
| GPIO_AON_16 | C5 | SPI CS0, ADC U11 ~CS | LPI2C2_SCL | conflict: I2C traffic toggles the ADC chip select |
| GPIO_AON_17 | D6 | SPI MISO from U11 SDO | INT1_COMBO (link DNP), DC_GPIO2 (J47) | compatible as input |
| GPIO_AON_18 | E6 | SPI MOSI to U11, U12 | CAN3_TX, DC_INT, INT2_COMBO (DNP) | conflict: CAN3 drives the SPI data line |
| GPIO_AON_19 | D5 | SPI SCK to U11, U12 | LPUART12_TXD, ENET2_INT_B, DC_RESET | conflict: LPUART12 drives the SPI clock |
| GPIO_AON_22 | C3 | I2C SDA, STS40 U3 | SAI1_TX_SYNC | conflict: SAI drives the I2C line push-pull |
| GPIO_AON_23 | C2 | I2C SCL, STS40 U3 | SAI1_TX_BCLK | conflict: SAI drives the I2C line push-pull |
| GPIO_AD_12 | P17 | PHY1 RXD2 / strap | ENET4_INT_B (PHY4 RXD2_INTB); SPDIF_LOCK TP; J39 | same |
| GPIO_AD_13 | N15 | PHY1_RST_B | ENET4_RST_B; SPDIF_SR_CLK TP; J39 | same |
| GPIO_AD_15 | N16 | config input, JP2 to +3.3V, R107 4.7k down | SD1_CD_B, SPDIF_IN, FLASH_RST (to U361), headers | compatible while JP2 is open |
| GPIO_AD_16 | N17 | PHY0 LED1/PHYAD1 (LED1_IN) | ECAT_LINK0 (PHY0 LED1/PHYAD1), BT_RST#, SPDIF_OUT | same strap; **HARMFUL** if driven during PHY reset |
| GPIO_AD_17 | M17 | PHY1 LED1/PHYAD1 (LED1_OUT) | ECAT_LINK1 (PHY4 LED1/PHYAD1), WL_RST# | same strap; **HARMFUL** if driven during PHY reset |
| GPIO_AD_18 | K16 | EEPROM SCL | I3C2_SCL (EEPROM U48, IMU U46) | same |
| GPIO_AD_19 | L13 | EEPROM SDA | I3C2_SDA | same |
| GPIO_AD_24 | M13 | PHY0 RXD2 / strap | ENET0_INT_B (PHY0 RXD2_INTB) | same |
| GPIO_AD_25 | M15 | PHY0_RST_B | ENET0_RST_B | same |
| GPIO_AD_27 | M16 | **ADC_MCLK** | **USER_LED_CTL1** | **HARMFUL** (F1) |
| GPIO_AD_30 | L17 | PHY_MDC | NETC_ECAT_MDC | same |
| GPIO_AD_31 | K17 | PHY_MDIO | NETC_ECAT_MDIO | same |
| GPIO_AD_33 | J16 | ECAT_SYNC0, TP25 only | SINC2_EMBIT (U45 DOUT), BT_UART10_RXD | compatible |
| GPIO_AD_34 | J15 | ADC_nSYNC | SD1_VSELECT, BT_UART10_CTS | **HARMFUL** |
| GPIO_B2_07 | A6 | FLEXSPI1_A_DQS, TP24 | FLEXSPI1_A_DQS, TP68 | same |
| GPIO_B2_08 | A7 | FLEXSPI1_A_SCLK | FLEXSPI1_A_CLK | same |
| GPIO_B2_09 | D10 | FLEXSPI1_A_SS0_B | FLEXSPI1_A_SS0 | same |
| GPIO_B2_10..13 | A10, B9, A8, B8 | FLEXSPI1_A_DATA00..03 | FLEXSPI1_A_D0..D3 | same |
| GPIO_EMC_B1_00..04 | H3, H4, K2, G3, J4 | MII option, R111..R115 DNP (open) | ENET3 RGMII via U96..U98 | compatible (open on AIF) |
| GPIO_EMC_B1_09 | E1 | ENABLE_2.5VS (U5 enable), R61 100k down | ENET3 RXD0 via U100 (input); SEMC_A0 DNP | compatible as input. An output or pull-up turns on @2.5VS |
| GPIO_EMC_B1_11 | F2 | MII option, R116 DNP | ENET3 RX_EN via U101 | compatible |
| GPIO_EMC_B1_18 | D1 | LOADCELL_V_SELECT (U4 IN), R64 100k up to +5V (F12) | SEMC_A9 (R166 fitted) to SDRAM | conflict if SEMC is used: changes the excitation voltage |
| GPIO_EMC_B1_23 | F1 | ENABLE_5.0VS (U6 enable), R65 100k down | ENET2_RGMII_RXD3 (input); SEMC_A10 DNP | compatible as input |
| GPIO_EMC_B1_32, 34..38 | J1, L2, L1, M1, N1, M2 | MII option, R117..R122 DNP | HyperRAM U15 data/clock (FlexSPI2) | compatible (open on AIF) |
| GPIO_EMC_B1_39 | P1 | LED DL2 | FLEXSPI2_A_SS0 (HyperRAM ~CS) | conflict, low: HyperRAM access toggles DL2 |
| GPIO_EMC_B1_40 | N2 | LED DL4 | FLEXSPI2_A_DQS (HyperRAM RWDS) | conflict, low |
| GPIO_EMC_B1_41 | R1 | LED DL1 (user LED) | FLEXSPI2_A_CLK (HyperRAM CK) | conflict, low |
| GPIO_EMC_B2_01 | R2 | LED DL5 | SEMC_D17 (SDRAM U16) | conflict, low (SEMC only) |
| GPIO_EMC_B2_05..12 | T4, T6, T7, U4, U5, U6, P6, R5 | PHY0 RMII | ENET0 RMII (PHY0) | same |
| GPIO_EMC_B2_13..20 | R6, N8, R4, R7, U7, P8, U8, R8 | PHY1 RMII | ENET4 RMII (PHY4) | same |
| GPIO_SD_B2_05 | E15 | TP2 only | FLEXSPI1_B_DQS (R2157 to J71) | compatible |
| USB1_DP / USB1_DN | E17 / E16 | USB1 to J5 USB-C | OTG1 to J33 | same |
| USB1_VBUS | D17 | VBUS from J5 | 5V_USB_OTG1 | same |

### System and analog pins

| Pin | Ball | AIF254-4 | EVK | Status |
|---|---|---|---|---|
| POR_B | T10 | MCU_PORB, no fitted pull-up | POR_PIN_RST_B, R2102 100k up | different, see [Reset](#reset) |
| ONOFF | U10 | floating | SW2 | different |
| WAKEUP | T8 | floating | SW4, R37 100k up | different |
| PMIC_ON_REQ | U9 | R75 100k up, no load | U1 enable | different |
| PMIC_STBY_REQ | T9 | TP1 | TP8 | same |
| XTALI / XTALO | U16 / T16 | Y4 24 MHz | Y2 24 MHz | same frequency |
| RTC_XTALI / RTC_XTALO | T13 / U13 | Y3 32.768 kHz | Y1 32.768 kHz | same frequency |
| DCDC_MODE / DCDC_PSWITCH | L6 / L5 | low / high | low / high | same |
| ADC_VREFH | H16 | R77 10k to GND | internal VREF (J10 open) | different (F14) |
| TEST_MODE | T11 | GND | GND | same |

Pads used on the EVK only (for example GPIO_AD_26, GPIO_AON_05..07, GPIO_B1_xx, GPIO_SD_B1_xx) are unconnected on the AIF254-4; see the [AIF unconnected-pad list](AIF254-4.md#mcu-pin-assignment-u9).

## SDK board-support reuse

| SDK EVK item | Reuse on the AIF254-4 | Reason |
|---|---|---|
| CM33 `pin_mux.c` | reused unchanged | It sets the debug UART only (LPUART1, same pads) ([AIF firmware support](AIF254-4.md#firmware-support)) |
| CM7 `pin_mux.c` | **overridden** (`boards/aif254-4/sdk/cm7/pin_mux.c`, only GPIO_EMC_B1_41) | The EVK version drives GPIO_AD_27 (F1) |
| LED / board name | **overridden** (`boards/aif254-4/include/aied_board.h`) | Different LED pad |
| `clock_config` | reused unchanged | Same 24 MHz and 32.768 kHz crystals |
| DCDC setup | reused unchanged | Same DCDC_MODE / DCDC_PSWITCH straps |
| FlexSPI FCB | reused unchanged | Same device, port, pads; DQS floating on both |
| MCUboot bootloader | reused unchanged | Uses UART + FlexSPI1 port A only |
| CM33 `hardware_init.c`, `app.h` (direct ROM boot) | **overridden** | TRDC setup before `Prepare_CM7()` (F6) |
| Standalone linker | NXP bootloader XIP linker on both boards | F7 |
| Boot-header DCD / XMCD for SEMC SDRAM or FlexSPI2 HyperRAM | must stay disabled | The AIF254-4 has no SDRAM and no HyperRAM; those pads drive LEDs and rails. Whether the pinned SDK enables one: not determined |
| ENET/NETC RMII pin mux, PHY0 and PHY4 | reusable for AIF PHY0 / PHY1 | Same pads, straps and reset pads (this page) |
| PHY driver | RTL8201F driver reusable; addresses 2 and 3 | Same part and straps. The AIF254-4 has no RTL8211F |
| EtherCAT examples | **must be overridden** | EVK ECAT wiring (use case 2, MII, rework) differs; RMII ECAT support not determined |
| USB examples | device mode on USB1 only | No ID, power switch or over-current pad on the AIF254-4 |
| Peripheral examples on GPIO_AON_04, 15..19, 22, 23, GPIO_AD_27, 34 | **do not use** | Harmful or conflicting pads, see the [pad table](#pad-level-comparison) |

## Features on one board only

AIF254-4 only:

- AD7767 ADC + MAX9939 PGA load-cell chain, J6.
- Switched sensor rails @2.5VS / @5.0VS (U5, U6) and excitation switch U4.
- STS40 temperature sensor (I2C on GPIO_AON_22/23).
- EtherCAT P connectors J3/J4 with power extraction, 12 V input.
- USB-C connector J5.
- Tag-Connect J1 (SWD + UART).
- Config jumper JP2 on GPIO_AD_15.

EVK only:

- On-board MCU-Link debugger and VCOM; FT232 second serial (LPUART12).
- 20-pin JTAG connector J37.
- Second QSPI NOR (port B), octal NOR U11, flash daughter-card J71.
- HyperRAM U15 and SDRAM option U14/U16.
- LPSPI NOR U13.
- Three RGMII gigabit PHYs (U27, U29, U34) and the ENET4 daughter-card connector J134.
- SD card J15, M.2 socket J36.
- USB2 OTG, CAN1/CAN3 transceivers.
- Audio codec WM8962, DMICs, SPDIF.
- SINC2 modulator U45, IMU U46, accelerometer U115.
- Arduino, mikroBUS-style, FlexIO and audio headers.
- Buttons SW2 ONOFF, SW4 WAKEUP, SW8 GPIO.

## Findings and anomalies that matter for porting

| Item | Board | Topic | Porting note |
|---|---|---|---|
| [F1](AIF254-4.md#findings) | AIF254-4 | GPIO_AD_27 = ADC_MCLK | Never run EVK CM7 pin mux on the AIF254-4 |
| [F3](AIF254-4.md#findings) | AIF254-4 | DQS to TP24 only | Same as the EVK (TP68). FCB loopback setting applies |
| [F5](AIF254-4.md#findings) | AIF254-4 | Boot switch setting | Flash boot measured. Switch order differs from the EVK |
| [F6](AIF254-4.md#findings) | AIF254-4 | TRDC before `Prepare_CM7()` | Board-port override for direct ROM boot |
| [F7](AIF254-4.md#findings) | both | `mflash` during XIP | XIP linker runs flash drivers from ITCM on both boards |
| [F8](AIF254-4.md#findings) | AIF254-4 | Warm reset, DL1 stops | Open. EVK behaviour not recorded on the board pages |
| [F9](AIF254-4.md#findings) | AIF254-4 | GPIO_B2_05 symbol ball "Q9" | Unused pad. On the EVK, GPIO_B2_05 (A9) is FLEXSPI1_A_D6 |
| [F12](AIF254-4.md#findings) | AIF254-4 | GPIO_EMC_B1_18 pulled to +5V | EVK SEMC_A9 pad. Drive it early as output |
| [F13](AIF254-4.md#findings) | AIF254-4 | USB-C CC not connected | EVK USB examples work in device mode with an A-to-C cable only |
| [F14](AIF254-4.md#findings) | AIF254-4 | ADC_VREFH to GND | EVK internal-ADC examples do not apply |
| [F15](AIF254-4.md#findings) / [A11](MIMXRT1180-EVK.md#notes-and-anomalies) | both | PHY straps on MCU pads | Same pads on both boards (GPIO_AD_16/17, 24/12) |
| [F16](AIF254-4.md#findings) | AIF254-4 | PHY pin 1 "RST" | The EVK netlist names pin 1 RSET (R1097 2.49k): the AIF R40/R43 are RSET |
| [F17](AIF254-4.md#findings) | AIF254-4 | No POR_B pull-up | EVK has R2102 100k |
| [A1](MIMXRT1180-EVK.md#notes-and-anomalies) | EVK | Octal U11 on GPIO_B2_03..06 | Those pads are unconnected on the AIF254-4 |
| [A5](MIMXRT1180-EVK.md#notes-and-anomalies) | EVK | LPUART1 also on headers | EVK only. No effect on the AIF254-4 |
| [A6](MIMXRT1180-EVK.md#notes-and-anomalies) | EVK | ENET2_INT_B on GPIO_AON_19 | GPIO_AON_19 is the ADC SPI clock on the AIF254-4 |
| [A9](MIMXRT1180-EVK.md#notes-and-anomalies) | EVK | ECAT LEDs on RGMII pads | No ECAT LEDs on the AIF254-4 |
| [A12](MIMXRT1180-EVK.md#notes-and-anomalies), [A13](MIMXRT1180-EVK.md#notes-and-anomalies) | EVK | Reset and boot switch defaults | EVK only. Check the EVK switch before you compare boot results |
| [A14](MIMXRT1180-EVK.md#notes-and-anomalies) | both | No IO2/IO3 pull-ups on the NOR | Same on the AIF254-4 |
| [A15](MIMXRT1180-EVK.md#notes-and-anomalies) | EVK | ECAT1 MII shares HyperRAM pads | The AIF254-4 MII option for PHY1 uses the same GPIO_EMC_B1 pads; its LEDs sit on GPIO_EMC_B1_39..41 |

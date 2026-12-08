# MIMXRT1180-EVK board reference (Rev C4, MCU MIMXRT1189)

This page describes the NXP MIMXRT1180-EVK, Rev C4. The MCU is the MIMXRT1189CVM8C (U6). The page is for firmware engineers and AI agents. Tables use reference designators, MCU pads, BGA balls and net names, so you can search them with grep.

Sources:

- The KiCad 10 clone in `hw_reference/MIMXRT1180-EVK/`. The schematic is the source of truth. A netlist exported from it with `kicad-cli sch export netlist` gives 1739 parts and 1370 nets. 357 parts are DNP.
- Pre-extracted data in `hw_reference/MIMXRT1180-EVK/data/` (`design.json`, `sheet_plan.json`, `text_pages.json`) and `reports/ARCH.md`.
- Jumper defaults, notes and the boot-mode table are not in the KiCad connectivity. They come from the text of the original NXP PDF, `SPF-50577_c4.pdf`, Rev C4, dated 2025-02-28. Each one is marked "(PDF p.N)".

Conventions:

- "Pad" is the MCU pad name, for example `GPIO_AD_27`. "Ball" is the BGA289 ball, for example `M16`.
- `SENSOR_3V3` is the main 3.3 V rail. The PDF labels it `VDD_3V3`; the exported net name is `SENSOR_3V3` (see `PLAN.md` change log).
- `Rnnn(0)` is a 0-ohm option resistor. `(0,DNP)` means the option is not fitted, so that path is open by default.
- "Not determined" means the files do not give the fact.

## Quick lookup

| Item | Ref | MCU pad (ball) | Net | Notes |
|---|---|---|---|---|
| User LED green "LED1" | D6 via Q7 (NPN), R35 2.2k | GPIO_AD_27 (M16) | USER_LED_CTL1 | Active high: GPIO high turns Q7 on and lights D6. D6 anode: R32 220 Ω to SENSOR_3V3. |
| User LED red "LED2" | D7 via Q8, R36 2.2k | GPIO_AD_26 (M14) | USER_LED_CTL2 | Active high. |
| Console UART TX | U61 (to MCU-Link) | GPIO_AON_08 (B1) | LPUART1_TXD | R74 0R, R1076 100 Ω, U61 A2/B2, R846 0R, U55 P0_25 (TRG_FC0_TXD net name). |
| Console UART RX | U61 | GPIO_AON_09 (A5) | LPUART1_RXD | R76 0R, R848 100 Ω, U61 A1/B1, R847 0R, U55 P0_24 (TRG_FC0_RXD net name). |
| Boot NOR flash, FlexSPI1 port A | U12 W25Q128JWSIQ (1.8 V) | GPIO_B2_07..13 | FLEXSPI1_A_* | Through TMUX136 U69/U70/U71. J75 = 2-3 (SEL=0, A port) and J59 = 2-3 (EN low) select U12 (PDF p.9). |
| Second QSPI NOR, FlexSPI1 port B | U10 W25Q128JWSIQ (1.8 V) | GPIO_SD_B2_06..11 | FLEXSPI1_B_* | Through U66/U67/U68. SEL = GPIO_AD_04 (R904). J58 = 2-3 (EN low). |
| Flash supply | L2 ferrite from VDD_1V8 | NVCC_GPIO2 (F9, F10), NVCC_SD2 (H12, H13) | FLASH_VCC | 1.8 V by default. R20 (0R, DNP) is the 3.3 V option. |
| HyperRAM | U15 W956A8MBYA5K (3 V) | GPIO_EMC_B1_30..41 | FLEXSPI2_A/B_* | Fitted by default. The SDRAM option is mostly DNP. |
| Boot mode switch | SW5 (4-pos DIP) | GPIO_AON_00/01/02 (F8, B7, B6) | BOOT_MODE[0..2] | ON = 1 (R1314-R1316 1 kΩ to 3.3 V). OFF = 0 (R707/R709/R711 100 kΩ to GND). |
| JTAG/SWD connector | J37 (2x10, 2.54 mm) | GPIO_AON_10..14 | JTAG_* | TMS/SWDIO = GPIO_AON_14 (B2), TCK/SWCLK = GPIO_AON_13 (A2), TDO/SWO = GPIO_AON_11 (A4). |
| On-board debugger | U55 LPC55S69 (MCU-Link), USB J53 | - | IF_*, DBGIF_* | JP5 open (default) = MCU-Link debugs the RT1180 (PDF p.25). |
| Reset button | SW3 "POWER RESET" | POR_B (T10) | POR_CTL, POR_PIN_RST_B | Through U361A and J90 (default 1-2). |
| Other buttons | SW2 ONOFF, SW4 WAKEUP, SW8 GPIO INT, SW7 "POR_B RST" | ONOFF (U10), WAKEUP (T8), GPIO_AON_04 (B4), - | ONOFF, WAKEUP, GPIO_BUTTON, RST_TGTMCU_B | SW7 reaches POR_B only through J88, which is open by default (PDF p.24). |
| Main 3.3 V | U1 MP2143DJ to J3 | NVCC_AON, NVCC_GPIO_AD, NVCC_EMC1/2 | SENSOR_3V3 | U1 EN is driven by PMIC_ON_REQ (U9). |
| Main 1.8 V | U4 AMS1117-1.8 to J4 | NVCC_GPIO1 (E11, D11) | VDD_1V8 | |
| 24 MHz crystal | Y2 | XTALI (U16), XTALO (T16) | | R62 1 MΩ (DNP) across the crystal. |
| 32.768 kHz crystal | Y1 | RTC_XTALI (T13), RTC_XTALO (U13) | | |
| SD card | J15 via TMUX136 U63/U64/U65 | GPIO_SD_B1_00..05 | SD1_* | J76 = 1-2 (SEL=1, B port = SD card). J57 = 2-3 (EN low). CD = GPIO_AD_15. |
| Ethernet MDIO bus (all 5 PHYs) | U121, U27, U29, U34, U123, J134 | GPIO_AD_30 (L17) MDC, GPIO_AD_31 (K17) MDIO | NETC_ECAT_MDC/MDIO | PHY addresses (derived from straps): PHY0 = 2, PHY1 = 5, PHY2 = 4, PHY3 = 7, PHY4 = 3. |

### Firmware cross-check against `boards/mimxrt1180_evk/board.yml`

| board.yml item | KiCad result | Status |
|---|---|---|
| `qspi_nor.family: Winbond W25Q128JWSIQ` | U10 and U12 are W25Q128JWSIQ, 128 Mbit, 1.7-1.95 V (BOM description). | Match |
| `board_population: Two devices (U10 and U12) ... on FlexSPI1 A/B paths` | U12 is on FlexSPI1 port A (behind U69-U71). U10 is on FlexSPI1 port B (behind U66-U68). | Match |
| "FlexSPI1 port A W25Q128JW at 1.8 V" (project context) | U12 VCC = FLASH_VCC = VDD_1V8 through L2. NVCC_GPIO2 = FLASH_VCC. | Match |
| Port A device selection | U12 is reached only when J75 = 2-3 (SEL low) and J59 = 2-3 (EN low). Other jumper positions select octal flash U11 or disconnect the flash. | Not in board.yml. Add it as a precondition. |
| `hyperram.present: true` | U15 W956A8MBYA5K is fitted on FlexSPI2 (GPIO_EMC_B1_30..41), supply SENSOR_3V3 (3.3 V). The BOM description says "64MB". The PDF block text says "HyperRAM (64Mb)". | Match (capacity: see anomaly A10) |
| User LED on GPIO_AD_27 | D6 green, active high, through Q7. | Match |
| LPUART1 on GPIO_AON_08/09 | Yes. Routed to the MCU-Link VCOM (U55 via U61). It is also routed with fitted 0R to J70 (pins 3/4) and J39 (B1/B2). | Match. Note: shared with headers (anomaly A5). |
| Not in board.yml | U11 MT35XU512ABA2G12-0AAT (512 Mbit octal) is fitted, but its CS/CLK/DQS links R296/R297/R298 are DNP. | Information |

## Overview

- Board: MIMXRT1180-EVK. Schematic SCH-50577, PDF SPF-50577, Rev C4, 2025-02-28 (PDF p.1).
- Rev C4 changes (PDF p.1): RT1180 silicon changed from MIMXRT1189CVM8B to MIMXRT1189CVM8C. Notes were added on p.15 and p.19: "No POE function supported."
- Parts: 1739 reference designators, 357 DNP. The PCB has 2206 footprints, 6 copper layers (`reports/verify_report.md`).

### Sheet list

| # | Sheet file | Content |
|---|---|---|
| 1 | 01_Cover | Page index, notes, revision history (text only) |
| 2 | 02_Block_Diagram | Block diagram (text only) |
| 3 | 03_Main_Power | Barrel jack J2, reverse/over-voltage protection Q1/Q2/Q3, power switch SW1, 5 V source select J1, 5 V to 3.3 V DCDC U1, mounting holes |
| 4 | 04_Power_Domain | 3V3 LDO U3 for BBSM, 1V8 LDO U4, NVCC_SD LDO U5, SD power switch Q6, buttons SW2/3/4/7/8, user LEDs D6/D7 |
| 5 | 05_RT1180_Part1 | U6 A-E: BBSM/SNVS, RTC crystal Y1, AON/ADC/VREF supplies, DCDC, GND, 24 MHz crystal Y2 |
| 6 | 06_RT1180_Part2 | U6 F-I: GPIO_AON, GPIO_SD_B1/B2 (FlexSPI), GPIO_AD, GPIO_B1/B2; level shifters U417/U418 |
| 7 | 07_RT1180_Part3 | U6 J-K: GPIO_EMC (SEMC) bank, USB PHY; ENET0/2/3/4 option resistors |
| 8 | 08_SD_Card | SD switches U63-U65, SD socket J15 |
| 9 | 09_FlexSPI_Flash | Port A: U12 QSPI, U11 octal, switches U69-U71. Port B: U10 QSPI, switches U66-U68. Flash daughter card J71 |
| 10 | 10_LPSPI_Flash | U13 MX25L4006E on LPSPI1 |
| 11 | 11_SDRAM_HyperRAM | SDRAM U14/U16 (option), HyperRAM U15 |
| 12 | 12_DMIC | DMICs U116-U119, 8-channel DMIC header J67 |
| 13 | 13_SAI | Codec U369 WM8962, headphone J101, mic P2, speaker headers J95/J96 |
| 14 | 14_SPDIF | SPDIF buffers U22/U23, RCA J24/J27 (DNP), transformers T1/T2 (DNP) |
| 15 | 15_PHY0_RMII_MII_ECAT0 | PHY0 U121 RTL8201FI, RJ45 J28, EEPROM U48 |
| 16 | 16_PHY1_RGMII | PHY1 U27 RTL8211FDI, RJ45 J29, MDIO level shifter U125 |
| 17 | 17_PHY2_RGMII | PHY2 U29 RTL8211FDI, RJ45 J30, switches U103/U106 |
| 18 | 18_PHY3_RGMII | PHY3 U34 RTL8211FDI, RJ45 J31, switches U96-U101 |
| 19 | 19_PHY4_RMII_MII_ECAT1 | PHY4 U123 RTL8201FI, RJ45 J32 |
| 20 | 20_RGMII_MII_RMII_DC | ENET4 daughter-card connector J134 |
| 21 | 21_USB | USB OTG1 J33, OTG2 J68, VBUS switches U37/U39 |
| 22 | 22_CAN | CAN transceivers U41 (CAN1), U42 (CAN3), headers J34/J35 (DNP) |
| 23 | 23_M2_Socket | M.2 socket J36 (Wi-Fi/BT), level translators U43/U44/U126, 32 kHz oscillator Y3 |
| 24 | 24_Boot | Boot switch SW5, reset logic U361, ISP control U362/U365/U366, voltage monitor U356 |
| 25 | 25_MCU_Link | MCU-Link U55 LPC55S69, USB J53, debug buffers U56-U61, LDO U62 |
| 26 | 26_Interface_JTAG | JTAG J37, FlexIO header J69, Arduino J39/J41/J44/J45 |
| 27 | 27_Audio_Extension | Audio main J47, audio aux J48 |
| 28 | 28_SINC_I3C | Delta-sigma modulator U45, I3C IMU U46 |
| 29 | 29_Serial_to_USB | FT232RQ U72, USB J60, buffer U73 |
| 30 | 30_MISC | Accelerometer U115, I2C header J51, LEDs D31-D35 (ECAT LEDs), mikroBUS-style sockets J62/J70 |
| 31 | 31_Use_Case_Description | Ethernet PHY use-case option tables (text only) |

### Block diagram

```mermaid
flowchart LR
  PWR["J2 5V jack / USB VBUS<br/>J1 select -> 5V_SYS"] --> U1["U1 MP2143 -> SENSOR_3V3"]
  PWR --> U3["U3 LDO -> VDD_BBSM_3V3"]
  U1 --> U4["U4 LDO -> VDD_1V8 -> FLASH_VCC"]
  U6(("U6 MIMXRT1189"))
  U6 -- "FlexSPI1 A (U69-71)" --> U12["U12 W25Q128JW"]
  U6 -- "FlexSPI1 A option" --> U11["U11 MT35XU512 (links DNP)"]
  U6 -- "FlexSPI1 B (U66-68)" --> U10["U10 W25Q128JW / J71 card"]
  U6 -- "FlexSPI2 (EMC_B1)" --> U15["U15 HyperRAM"]
  U6 -- "SEMC option (DNP)" --> U14["U14/U16 SDRAM"]
  U6 -- "SD_B1 (U63-65)" --> J15["J15 SD card / M.2 SDIO"]
  U6 -- "ENET0 RMII" --> PHY0["U121 PHY0 J28"]
  U6 -- "ENET1 RGMII 1.8V" --> PHY1["U27 PHY1 J29"]
  U6 -- "ENET2 RGMII" --> PHY2["U29 PHY2 J30"]
  U6 -- "ENET3 RGMII" --> PHY3["U34 PHY3 J31"]
  U6 -- "ENET4 RMII" --> PHY4["U123 PHY4 J32 / J134"]
  U6 -- "USB1/USB2" --> USB["J33 / J68"]
  U6 -- "CAN1/CAN3" --> CAN["U41 / U42"]
  U6 -- "SAI1, LPI2C2" --> AUD["U369 WM8962"]
  U6 -- "LPUART1, SWD" --> MCL["U55 MCU-Link (J53)"]
  U6 -- "LPUART12" --> FT["U72 FT232 (J60)"]
  U6 -- "SDIO, UART10, PCM" --> M2["J36 M.2"]
```

## Main ICs

| Ref | Part | Function | Sheet | Supply | MCU interface |
|---|---|---|---|---|---|
| U6 | MIMXRT1189CVM8C | MCU, BGA289 | 05-07 | see "MCU supply banks" | - |
| U1 | MP2143DJ | 5 V to 3.3 V buck, 3 A | 03 | VIN from 5V_SYS via R12; out DCDC_3V3 | EN from PMIC_ON_REQ (R15 10k) and U2 ~RESET |
| U2 | UM805RE | Voltage monitor, 2.63 V | 03 | VDD_BBSM_3V3 | ~RESET drives U1 EN |
| U3 | UM1750S-00 | LDO, adjustable, 350 mA (VLDO_3V3) | 04 | IN 5V_SYS, SHDN tied to 5V_SYS | always on |
| U4 | AMS1117-1.8 | LDO 1.8 V, 1 A | 04 | IN SENSOR_3V3 via R22; out to J4 | - |
| U5 | UM1750S-00 | LDO for NVCC_SD (3.3 V or 1.8 V) | 04 | IN 5V_SYS; SHDN = DCDC_3V3_PG | GPIO_AD_34 SD1_VSELECT via J135, Q5 |
| U10 | W25Q128JWSIQ | QSPI NOR 128 Mbit, 1.8 V | 09 | FLASH_VCC | FlexSPI1 port B, A side of U66-U68 |
| U11 | MT35XU512ABA2G12-0AAT | Octal NOR 512 Mbit, 1.8 V | 09 | FLASH_VCC | FlexSPI1 port A, B side of U69-U71, plus GPIO_B2_03..06 (D4-D7). CS/CLK/DQS links DNP. |
| U12 | W25Q128JWSIQ | QSPI NOR 128 Mbit, 1.8 V | 09 | FLASH_VCC | FlexSPI1 port A, A side of U69-U71 |
| U13 | MX25L4006EM2R-12G | SPI NOR 4 Mbit, 3.3 V | 10 | SENSOR_3V3 | LPSPI1: GPIO_AON_04..07 |
| U14, U16 | W9825G6KH | SDRAM 4M x 16 x 4, 3.3 V | 11 | SDRAM_3V3 (L9 from SENSOR_3V3) | SEMC; most links DNP |
| U15 | W956A8MBYA5K | HyperRAM, 3 V | 11 | SENSOR_3V3 | FlexSPI2: GPIO_EMC_B1_30..41 |
| U27, U29, U34 | RTL8211FDI-CG | Gigabit PHY, RGMII | 16, 17, 18 | PHYn_* from SENSOR_3V3; PHY1 DVDD_RG = VDD_1V8 | ENET1/2/3 RGMII |
| U121, U123 | RTL8201FI-VC-CG | 10/100 PHY, RMII/MII | 15, 19 | PHY0_3V3 / PHY4_3V3 (ferrite from SENSOR_3V3) | ENET0 / ENET4, or ECAT0 / ECAT1 MII |
| U48 | 24LC32A | I2C EEPROM 32 kbit | 15 | SENSOR_3V3 | I3C2/I2C bus: GPIO_AD_18/19 |
| U37, U39 | NX5P3090UK | USB VBUS power switch | 21 | 5V_SYS | FAULT to GPIO_AD_11 / GPIO_AD_06 |
| U41, U42 | TJA1057GT/3 | CAN transceiver | 22 | VCC 5V_SYS, VIO SENSOR_3V3 | CAN1: GPIO_AON_06/07; CAN3: GPIO_AON_18/03 |
| U43, U44 | 74AVC8T245PW | 8-bit translators, M.2 | 23 | WL_3V3 / VDD_1V8 | BT UART, PCM, wake, reset |
| U126 | NTS0102 | I2C translator, M.2 | 23 | VDD_1V8 / WL_3V3 | LPI2C2 |
| U125 | NTS0102 | MDIO translator, PHY1 | 16 | PHY1_DVDDRG / PHY1_DVDD33 | MDC/MDIO |
| U45 | AMC1106M05DWV | Delta-sigma modulator (SINC) | 28 | SINC_VDDA_5V, SENSOR_3V3 | GPIO_AD_32 CLKIN, GPIO_AD_33 DOUT |
| U46 | LSM6DSOXTR | IMU, I3C/I2C | 28 | VCC_I3C (SENSOR_3V3 via R772) | I3C2: GPIO_AD_18/19 |
| U115 | FXLS8974CFR3 | Accelerometer | 30 | SENSOR_3V3 | LPI2C2: GPIO_AON_15/16; INT1/INT2 links DNP |
| U369 | WM8962BECSN/R | Audio codec | 13 | CODEC_1V8, MICVDD, SENSOR_3V3 (DBVDD), 5V_SYS (SPKVDD) | SAI1 via J97-J100, LPI2C2, MCLK GPIO_AON_24 |
| U116-U119 | SPH0641LM4H-1 | PDM microphones (U119 DNP) | 12 | SENSOR_3V3 | DMIC_CLK GPIO_AD_00, data GPIO_AD_01..04 |
| U55 | LPC55S69JEV98 | MCU-Link debug probe | 25 | P3V3_SDA (U62 from USB J53) | SWD/JTAG, VCOM (LPUART1, LPUART12), ISP control |
| U72 | FT232RQ | USB to UART | 29 | DBUG_5V (USB J60) | LPUART12 via U73 |
| U361 | 74LVC07APW | Hex open-drain buffer, reset logic | 24 | VDD_1V8 | POR_B, OCT_FLASH_RST_B |
| U63-U71, U96-U101, U103, U106 | TMUX136MRSER | 2:1 analog switches | 08, 09, 17, 18 | SENSOR_3V3 | SD/SDIO, FlexSPI, ENET/ECAT muxing |

The full list of active parts, connectors and switches is in the appendix.

## Power

### Inputs and 5 V selection

| Source | Path | Net at J1 |
|---|---|---|
| DC barrel jack J2 (5 V) | DC_5V_IN, F1 5 A fuse, Q1/Q2 (FDMA530PZ) protection, Q3/D1 over-voltage sense, TVS1 | J1.A1 (pin 1) |
| USB OTG1 J33 VBUS | 5V_USB_OTG1, D41 | J1.A2 (pin 3) |
| USB OTG2 J68 VBUS | 5V_USB_OTG2, D42 | J1.A3 (pin 5) |
| MCU-Link USB J53 VBUS | P5V_SDA, U52 switch, 5V_SDA_PSW, D43 | J1.A4 (pin 7) |

- J1 (2x4 header) pins B1-B4 (2, 4, 6, 8) are all 5V_SYS. A jumper on one A-B pair selects the source. Default 1-2 = DC jack (PDF p.3).
- SW1 (slide switch) connects R9 to GND (SW1 pins 3, 6). This turns on the gate divider R8/R9 of Q2. It is the main power switch.
- JP1 (DNP) bypasses Q2. R1/R2 (DNP) bypass Q1.
- D3 (red/green): one LED on DC_5V_IN via R6, gated by Q4 (WALL_OVP_LED). The other LED is on 5V_SYS via R7.

### Regulators and rails

| Rail | Source | Vout | Enable / sequencing | Main consumers |
|---|---|---|---|---|
| 5V_SYS | J1 selection | 5 V | SW1 | U1, U3, U5, U37/U39/U41/U42 (0R), U369 SPKVDD, J45.B8, J47.B5/B6, J70.7, J134.59, SINC_VDDA_5V (L22) |
| VLDO_3V3 / VDD_BBSM_3V3 | U3 UM1750S, R40 0R | 3.3 V (R21 464k / R23 200k; PDF "Vfb=1V") | Always on with 5V_SYS | U2, D8 to VDD_BBSM_IN, U361 POR_CTL pull-up |
| DCDC_3V3 to SENSOR_3V3 | U1 MP2143DJ, L1 1 µH, then J3 | 3.3 V (R14 180k / R16 40.2k) | EN = PMIC_ON_REQ (U6 ball U9) via R15 10k, and U2 ~RESET (open drain). R17 (DNP) links U2 ~MR. | All 3.3 V I/O, PHYs, switches, sensors. 206 pins. |
| DCDC_3V3_PG | U1 PG | - | Drives U5 ~SHDN | U5, TP2 |
| VDD_1V8 | U4 AMS1117-1.8 (IN = SENSOR_3V3 via R22), then J4 | 1.8 V | Follows SENSOR_3V3. J4 default 1-2 (PDF p.4). | U6 NVCC_GPIO1, U361, U43/U44/U126, U410, PHY1 DVDD_RG (R457), J47.B4, CODEC_1V8 (R2135), VDD_USB_1P8 (L7) |
| FLASH_VCC | L2 120 Ω from VDD_1V8; R20 0R (DNP) from SENSOR_3V3 | 1.8 V | - | U10, U11, U12, J71, U417, U6 NVCC_GPIO2 and NVCC_SD2 |
| NVCC_SD | U5 UM1750S | 3.3 V default (PDF p.4). 1.8 V when Q5 adds R25 243k to the divider. | SHDN = DCDC_3V3_PG. Q5 gate = SD1_VSELECT (GPIO_AD_34) through J135 (default 1-2). J5 default open. | U6 NVCC_SD1 via R71, SD pull-ups R64/R65 |
| VSD_3V3 | Q6 IRLML6401 from SENSOR_3V3 | 3.3 V | Gate = SD_PWREN_B (GPIO_AD_14 via R139, R29). R30 10k pulls the gate low, so the card power is on by default. | J15 VDD |
| SDRAM_3V3 | L9 from SENSOR_3V3 | 3.3 V | - | U14, U16 |
| PHY0_3V3, PHY4_3V3 | L34 / L36 from SENSOR_3V3 | 3.3 V | - | U121, U123 |
| PHYn_DVDD33/AVDD33 (n=1..3) | 0R from SENSOR_3V3 | 3.3 V | - | U27, U29, U34 |
| PHYn_DVDDRG | PHY1: VDD_1V8 (R457). PHY2/3: SENSOR_3V3 (R510/R563). | 1.8 V / 3.3 V | - | RGMII I/O of U27 / U29, U34 |
| WL_3V3 | L33 from SENSOR_3V3 | 3.3 V | - | J36 M.2, U43/U44 |
| VCC_I3C | R772 0R from SENSOR_3V3 | 3.3 V | - | U46 |
| P5V_SDA, P3V3_SDA | J53 VBUS via L24; U62 XC6206 3.3 V LDO | 5 V / 3.3 V | U52 EN from MCU_POWER_EN | MCU-Link U55, buffers, U362/U365/U366 |
| V_TGTMCU | JP6 from SENSOR_3V3 | 3.3 V | JP6 default 1-2 (PDF p.25) | Target side of U56-U61, J56.A1 |
| DBUG_5V | J60 USB VBUS via L29 | 5 V | - | U72 FT232 |
| SINC_VDDA_5V | L22 from 5V_SYS | 5 V | - | U45 AVDD |

### MCU supply banks

| U6 supply pin(s) | Ball(s) | Net | Voltage (default) | Pads in bank (from NXP naming, not from the KiCad files) |
|---|---|---|---|---|
| NVCC_AON | F7 | SENSOR_3V3 | 3.3 V | GPIO_AON_xx |
| NVCC_GPIO_AD_1/2 | L12, M11 | SENSOR_3V3 | 3.3 V | GPIO_AD_xx |
| NVCC_EMC1_1..3 | J5, J6, K5 | SENSOR_3V3 | 3.3 V | GPIO_EMC_B1_xx |
| NVCC_EMC2_1..2 | N7, N6 | SENSOR_3V3 | 3.3 V | GPIO_EMC_B2_xx |
| NVCC_GPIO1_1..2 | E11, D11 | VDD_1V8 | 1.8 V | GPIO_B1_xx (ENET1 RGMII at 1.8 V) |
| NVCC_GPIO2_1..2 | F9, F10 | FLASH_VCC | 1.8 V | GPIO_B2_xx (FlexSPI1 port A) |
| NVCC_SD1 | C13 | NVCC_SD via R71 | 3.3 V / 1.8 V | GPIO_SD_B1_xx (SD card / SDIO) |
| NVCC_SD2_1..2 | H12, H13 | FLASH_VCC | 1.8 V | GPIO_SD_B2_xx (FlexSPI1 port B) |
| NVCC_BBSM | U11 | NVCC_BBSM | Not determined (internal output, see below) | GPIO_BBSM_xx |
| VDD_BBSM_IN | U12 | VDD_BBSM_IN via J6 (default 1-2) | 3.3 V (diode-OR D8 / D9) | - |
| VDD_AON_IN | U14 | VDD_AON_IN via J9 (default 1-2) from SENSOR_3V3 (R51) | 3.3 V | - |
| DCDC_IN_1..4, DCDC_IN_Q | M5-M8, L7 | MCU_DCDC_IN via J12 (default 1-2) from SENSOR_3V3 | 3.3 V | - |
| VDD_SOC_1..7 | H10, H8, H9, J10, J8, J9, K10 | VDD_SOC_IN via J14 (default 1-2) from L5 | DCDC output | - |
| VDDA_1P8_IN, VDDA_ADC_1P8 | M12, J13 | ADC_1V8_IN via L4 and J11 | J11 default 2-3 = VDD_AON_ANA (PDF p.5) | - |
| VDDA_ADC_3P3 | J14 | via L3 from VDDA_ADC_3P3 | 3.3 V, switched by U312 after ADC_1V8_IN | - |
| VDD_USB_3P3 | G12 | VDD_USB_3P3 (L8 from SENSOR_3V3) | 3.3 V | - |
| VDD_USB_1P8 | B17 | VDD_USB_1P8 (L7 from VDD_1V8; L6 from DCDC_1V8_OUT is DNP) | 1.8 V | - |
| ADC_VREFH | H16 | VDD_VREFH; J10 to VDD_1V8 | J10 default OPEN = internal VREF (PDF p.5) | - |
| VDDA_1P0, VDD_AON_DIG, VDD_AON_ANA, VDD_BBSM_ANA | N11, P11, P12, R12 | own nets (decoupling only); VDD_BBSM_ANA tied to NVCC_BBSM by R47 | internal LDO outputs (PDF p.5: "internal LDO output") | - |

### DCDC configuration (U6)

| Pin | Ball | Strap | Result |
|---|---|---|---|
| DCDC_MODE | L6 | R55 4.7k to GND fitted. R53 4.7k to MCU_DCDC_IN is DNP. | Low |
| DCDC_PSWITCH | L5 | R56 30k to MCU_DCDC_IN fitted. R57 0R to GND is DNP. | High |
| DCDC_LP_1..5 | T1, T2, T3, U3, U2 | L5 4.7 µH, then J14 to VDD_SOC_IN | Buck output to VDD_SOC |
| DCDC_SENSE | L8 | R2161 0R to VDD_SOC_IN | - |
| DCDC_1P8 | M4 | J77 (default 1-2) to DCDC_1V8_OUT. R58 0.005 Ω is DNP. | DCDC_1V8_OUT feeds only L6 (DNP). |
| Current-sense options | - | R41, R52, R54, R58, R59 (0.005 Ω, DNP), parallel to J6/J9/J12/J77/J14 | Remove the jumper to measure current. |

The function of each mode level is not stated in the files.

### Power sequencing (from the netlist)

1. 5V_SYS comes up (SW1 on, J1 source).
2. U3 makes VLDO_3V3, then VDD_BBSM_3V3 (R40). It feeds VDD_BBSM_IN (D8, J6) and U2 VCC.
3. U2 releases U1 EN when VDD_BBSM_3V3 is above 2.63 V. U1 also needs PMIC_ON_REQ high (U6 ball U9, R44 100k pull-up to NVCC_BBSM).
4. U1 makes DCDC_3V3. J3 connects it to SENSOR_3V3. U4 then makes VDD_1V8, and VDD_1V8 makes FLASH_VCC.
5. DCDC_3V3_PG enables U5 (NVCC_SD).
6. U312 switches VDDA_ADC_3P3 on after ADC_1V8_IN is present.
7. PMIC_STBY_REQ (T9) goes only to TP8.

## Clocks

| Ref | Part | Pins | Use |
|---|---|---|---|
| Y2 | 24 MHz crystal, 8 pF | U6 XTALI (U16), XTALO (T16) | Main oscillator. R62 1 MΩ DNP. |
| Y1 | 32.768 kHz crystal | U6 RTC_XTALI (T13), RTC_XTALO (U13) | RTC |
| - | - | CLK1_P (U15) TP10, CLK1_N (T15) TP11 | Test points only |
| X1, X2, X3 | 25 MHz crystal | U27, U29, U34 XTAL_IN/OUT | PHY1-3 |
| X4, X6 | 25 MHz crystal | U121, U123 CKXTAL1/2 | PHY0, PHY4. Clock options from the MCU are DNP: R1328/R1331/R1333 (CCM_ENET_REF_CLK_25M, GPIO_B2_02), R1330/R1332/R1334 (CCM_CLKO1_25M, GPIO_EMC_B2_02), R964/R1279 (OSC_25MHZ). |
| Y3 | 32.768 kHz oscillator | J36 SUSCLK via R686 | M.2 sleep clock |
| Y4 | 16 MHz crystal | U55 | MCU-Link |

## Reset

| Source | Net | Path to U6 | Jumper (default, PDF p.24) |
|---|---|---|---|
| SW3 "POWER RESET" | POR_CTL | U361A (pin 1 to 2), then J90, then POR_PIN_RST_B | J90 = 1-2 (connected) |
| SW7 "POR_B RST", J46.1, J62.2 (Arduino/click reset) | RST_TGTMCU_B | U361B (pin 3 to 4), then J88 | J88 = Open |
| MCU-Link reset | TRG_RST (U60 3Z) | U361C (pin 5 to 6), then J91 | J91 = 1-2 |
| Watchdog | EWM_OUT_B (GPIO_B2_02 via R115) | U361D (pin 9 to 8), then J89 | J89 = Open |
| Voltage monitor U356 (UM803RS) | U356 ~RESET | J92 | J92 = Open |
| POR_B to octal flash reset | POR_PIN_RST_B | U361E (pin 11 to 10), then J93, then OCT_FLASH_RST_B | J93 = 1-2 |
| GPIO flash reset | FLASH_RST (GPIO_AD_15 via R2158) | U361F (pin 13 to 12), then J94, then OCT_FLASH_RST_B | J94 = Open |

- POR_PIN_RST_B (U6 POR_B, ball T10) has R2102 100k to VDD_1V8. It also connects to D26 to JTAG_NSRST (J37.15).
- OCT_FLASH_RST_B does not reach U11 ~RESET by default (R293 DNP), and it does not reach J71.1 (R1094 DNP). U11 ~RESET has R287 10k to FLASH_VCC.
- ONOFF (U10): SW2. WAKEUP (T8): SW4 (pulled up to NVCC_BBSM by R37 100k).

## Boot mode

The boot-mode table is on PDF p.24. The on-chip default is "BOOTMODE[2:0] = 25-50 kohm PD".

| SW5 (pos 1..4) | BOOT_MODE[2:0] | Boot type |
|---|---|---|
| x000 | 000 | Boot from internal fuses |
| x001 | 001 | Serial downloader (USB1 or LPUART1) |
| x010 | 010 | USDHC2 8-bit 1.8 V eMMC 5.1 |
| x011 | 011 | uSDHC1 4-bit SD 3.0 |
| x100 | 100 | FlexSPI Quad SPI serial NOR (or octal SPI NOR in quad SPI NOR mode) |
| x101 | 101 | FlexSPI Quad SPI serial NAND 2k page (or octal SPI NAND in quad SPI NOR mode) |
| x110 | 110 | FlexSPI Quad SPI serial NAND 4k page (or octal SPI NAND in quad SPI NOR mode) |
| x111 | 111 | Test mode |

Switch wiring (netlist):

| SW5 position | Pins | Net | MCU pad (ball) | OFF | ON |
|---|---|---|---|---|---|
| 1 | A1/B1 | not connected | - | - | - |
| 2 | A2 / B2 | BOOT_MODE[2] | GPIO_AON_02 (B6) via R712 4.7k | R711 100k to GND = 0 | R1314 1k to SENSOR_3V3 = 1 |
| 3 | A3 / B3 | BOOT_MODE[1] | GPIO_AON_01 (B7) via R710 4.7k | R709 100k = 0 | R1315 1k = 1 |
| 4 | A4 / B4 | BOOT_MODE[0] | GPIO_AON_00 (F8) via R708 4.7k | R707 100k = 0 | R1316 1k = 1 |

- To boot from FlexSPI NOR (100), set SW5 position 2 ON and positions 3 and 4 OFF.
- The PDF prints "off,off.off,on" under the SW5 part. Read as positions 1..4, this gives 001 (serial downloader). The files do not say if this is the shipped setting.
- ISP automatic control: U55 drives DBGIF_ISP1/2/3_CTRL into open-drain buffers U362/U365/U366. These go through J102/J103/J104 (default Open) to BOOT_MODE[0]/[1]/[2]. The PDF note says: "If ISP Automatic Control is used, you need to configure SW5 to be x111 first."
- TEST_MODE (T11) is tied to GND.

## Debug and console

### JTAG/SWD connector J37 (2x10, 2.54 mm, BH25420B301)

| J37 pin | Net | U6 pad (ball) | Pull |
|---|---|---|---|
| 1 | JTAG_VREF | - | R718 100 Ω to SENSOR_3V3 |
| 2 | SENSOR_3V3 | - | - |
| 3 | JTAG_NTRST | GPIO_AON_10 (B5) | R717 10k (DNP) |
| 5 | JTAG_TDI | GPIO_AON_12 (A3) | R716 10k (DNP) |
| 7 | JTAG_TMS / SWDIO | GPIO_AON_14 (B2) | R715 10k (DNP) |
| 9 | JTAG_TCK / SWCLK | GPIO_AON_13 (A2) | R719 10k to GND (DNP) |
| 11 | JTAG_RTCK | - | R720 10k to GND (DNP) |
| 13 | JTAG_TDO / SWO | GPIO_AON_11 (A4) | - |
| 15 | JTAG_NSRST | via D26 to POR_PIN_RST_B | R714 10k (DNP) |
| 17 | JTAG_DE | - | R713 10k (DNP) |
| 19 | JTAG_DACK | - | R721 10k to GND |
| 4..20 even | GND | - | - |

The PDF note says that both JTAG and SWD are supported (PDF p.26).

### On-board MCU-Link (sheet 25)

- U55 LPC55S69JEV98, USB micro-AB J53 ("Debug USB"). Power: P5V_SDA, U52, U62, P3V3_SDA.
- The SWD path from the probe: U58 (TCK, TDI), U59 (SWDIO), U56 (TDO/SWO), U57 (reset). These are level shifters from P3V3_SDA to V_TGTMCU. They feed IF_* nets and U60 (NX3DV2567 4PDT switch).
- U60 connects IF_SWDIO, IF_SWCLK, IF_TDO_SWO and IF_RST to JTAG_TMS, JTAG_TCK, JTAG_TDO and TRG_RST. U60 S is driven by JP5: R842 pulls S up to V_TGTMCU.
  - JP5 open (default): "RT Debugger" (PDF p.25).
  - JP5 shorted: "External J56 Debugger" (PDF p.25).
- J56 (2x5, 1.27 mm) carries IF_SWDIO, IF_SWCLK, IF_TDO_SWO, IF_TDI, IF_RST, IF_ISPEN, IF_DETECT and V_TGTMCU.
- VCOM: U61 (74AVC4TD245) translates LPUART1 to TRG_FC0 (U55 P0_24/P0_25), and LPUART12 to TRG_FC1 (U55 P1_10/P1_11). DIR2/DIR4 = V_TGTMCU (MCU TX bits), DIR1/DIR3 = GND (MCU RX bits). U61 ~OE = Q15 drain (R849 pull-up). Q15 gate = HW_VER_6 (R829 pull-up to P3V3_SDA, JP2 default Open). U61 is enabled only while the MCU-Link has power.
- LEDs: D29 LED_USB_COMM (U55 P1_12), D30 LED_VCOM_ACT (U55 P1_15), D39 PIO0_5-ISP_EN-LED_SWD_ACT (U55 P0_5, JP3).
- SW6 resets U55 (RESETN via R809).
- Jumpers (PDF p.25): JP2 Open, JP4 Open, JP6 1-2, JP7 Open (also rev C3 note on PDF p.1). JP3 default: not determined.

### Console UART (LPUART1)

| Signal | U6 pad (ball) | Path | Also connected (fitted 0R) |
|---|---|---|---|
| LPUART1_TXD | GPIO_AON_08 (B1) | R74, R1076 100 Ω, U61 A2 to B2, R846, TRG_FC0_TXD (U55 P0_25) | J70.4, J39.B2 (R723) |
| LPUART1_RXD | GPIO_AON_09 (A5) | R76, R848 100 Ω, U61 A1 from B1, R847, TRG_FC0_RXD (U55 P0_24) | J70.3, J39.B1 (R722) |

- I/O voltage: NVCC_AON = SENSOR_3V3 (3.3 V). U61 VCCA = V_TGTMCU (3.3 V through JP6).

### Second serial: LPUART12 and the FT232 (sheet 29)

| Signal | U6 pad (ball) | Path |
|---|---|---|
| LPUART12_TXD | GPIO_AON_19 (D5) via R81 | U73 2A to 2Y, RXD232, U72 RXD. Also R1078 to U61 A4 (MCU-Link FC1). |
| LPUART12_RXD | GPIO_AON_20 (E5) via R82 | U72 TXD, TXD233, U73 1A to 1Y. Also R1077 to U61 A3. R897 10k pull-up. |

- U73 OE = USB_SUSPEND_B (U72 CBUS4). U72 is powered from J60 USB ("USB Device Only", PDF p.29). D37 shows TX/RX activity.

## MCU pin assignment (U6, all non-ground pins)

The table lists every U6 pin except VSS and DCDC_GND. It is generated from the KiCad netlist. "Connections" shows each part on the net. A 0R option is shown as `Rn(0)→NET[parts on that net]`. `(0,DNP)` marks an option that is not fitted, so that path is open by default. To find a function, search for its net name, for example `ENET4_TXD0` or `SAI1_MCLK`.

| Pad | Ball | Net at ball | Connections (Ref(value)→net[...]; DNP = not fitted) |
|---|---|---|---|
| GPIO_AD_00 | N12 | GPIO_AD_00 | R1067(0)→N105216901[J69.3], R867(0)→DMIC_CLK[R1021(0)→N105054073, U116.CLOCK, U117.CLOCK, U118.CLOCK, U119.CLOCK(DNP)], R869(0)→N102054567[J45.A8] |
| GPIO_AD_01 | R14 | GPIO_AD_01 | R1056(0)→N105217449[J69.4], R868(0)→DMIC_DATA0[R1022(0)→N105054132, R343(0)→N101293462], R870(0)→N102055899[J45.A7] |
| GPIO_AD_02 | R13 | GPIO_AD_02 | R100(0)→DMIC_DATA1[R1023(0)→N105054134, R344(0)→N101293775], R1064(0)→N105216903[J69.5], R736(0)→N102052753[J41.B1], R871(0)→N102055876[J45.A6] |
| GPIO_AD_03 | R15 | GPIO_AD_03 | R101(0)→DMIC_DATA2[R1024(0)→N105054136, R348(0,DNP)→N101293462], R1054(0)→N105217451[J69.6], R733(0)→N102052757[J41.B2], R872(0)→N102055853[J45.A5] |
| GPIO_AD_04 | P15 | GPIO_AD_04 | R102(0)→DMIC_DATA3[R1025(0)→N105054138, R350(0,DNP)→N101293775], R1069(0)→N105216905[J69.7], R731(0)→N102052761[J41.B3], R874(0)→N102055791[J45.A3], R904(0)→QSPI0_OCT1_SEL_B[U66.SEL, U67.SEL, U68.SEL] |
| GPIO_AD_05 | P13 | GPIO_AD_05 | R103(0)→WL_DEV_WAKE[U43.A8], R1059(0)→N105217453[J69.8], R729(0)→N102052765[J41.B4], R873(0)→N102055814[J45.A4] |
| GPIO_AD_06 | N13 | GPIO_AD_06 | J70.1, R104(0)→USB_OTG2_OC[R636(0)→N100171083], R1066(0)→N105216907[J69.9], R727(0)→N102038763[J39.B4], R747(0,DNP)→N102051892[R1049(0,DNP)→GPIO_AD_21, R746(100)] |
| GPIO_AD_07 | T17 | GPIO_AD_07 | R105(0)→USB_OTG2_PWR[R641(0,DNP)→N100171150], R1057(0)→N105217455[J69.10], R135(0)→WIFI_RST_B[U43.A1], R734(0)→N102038508[J39.B7], R749(0,DNP)→N102051905[R748(100)] |
| GPIO_AD_08 | T14 | GPIO_AD_08 | J62.1, R106(0)→USB_OTG2_ID[Q12.GATE, R640(10K)→SENSOR_3V3, R643(0)→N100169961], R1068(0)→N105216909[J69.11], R737(0)→N102038510[J39.B8] |
| GPIO_AD_09 | R16 | GPIO_AD_09 | R1058(0)→N105217467[J69.12], R107(0)→USB_OTG1_ID[Q11.GATE, R629(10K)→SENSOR_3V3, R632(0)→N99833086], R752(0)→N102040286[J44.4], R760(0,DNP)→N102051598[J44.7] |
| GPIO_AD_10 | R17 | GPIO_AD_10 | R1065(0)→N105216911[J69.13], R108(0)→USB_OTG1_PWR[R630(0,DNP)→N100169105], R136(0)→WIFI_WAKE_B_3V3[J105.2], R750(0)→N102040284[J44.2] |
| GPIO_AD_11 | P16 | GPIO_AD_11 | R1053(0)→USB_OTG1_OC[R625(0)→N101142474], R1055(0)→N105217469[J69.14] |
| GPIO_AD_12 | P17 | GPIO_AD_12 | R1073(0)→N105216913[J69.15], R109(0)→SPDIF_LOCK[TP16], R137(0)→ENET4_INT_B[R1313(0)→PHY4_RXD2_INTB, R2585(47K)→SENSOR_3V3, R2586(0)→N107755107], R730(0)→N102038480[J39.B5] |
| GPIO_AD_13 | N15 | GPIO_AD_13 | R1063(0)→N105217471[J69.16], R110(0)→SPDIF_SR_CLK[TP17], R138(0)→ENET4_RST_B[R1288(0)→PHY4_RST_B, R2587(0)→N107755122, R295(47K)→SENSOR_3V3], R732(0)→N102038482[J39.B6] |
| GPIO_AD_14 | N14 | GPIO_AD_14 | R1071(0)→N105216915[J69.17], R112(0)→SPDIF_EXT_CLK[TP18], R139(0)→SD_PWREN_B[R29(0)→N101370712] |
| GPIO_AD_15 | N16 | GPIO_AD_15 | J70.2, R1061(0)→N105217473[J69.18], R113(0)→SPDIF_IN[J25.1], R140(0)→SD1_CD_B[R257(0)→N100728650], R2158(0)→FLASH_RST[R2104(100K)→SENSOR_3V3, U361.I], R725(0)→N102038478[J39.B3] |
| GPIO_AD_16 | N17 | GPIO_AD_16 | R1072(0)→N105216917[J69.19], R116(0)→SPDIF_OUT[J26.2], R141(0)→BT_RST#[R669(0)→N101734122], R2159(0)→ECAT_LINK0[J28.14, R1116(4.7K,DNP)→GND, R1117(4.7K)→PHY0_VDD33, U121.LED1_PHYAD1] |
| GPIO_AD_17 | M17 | GPIO_AD_17 | R1062(0)→N105217475[J69.20], R118(0)→WL_RST#[R664(0)→N101734031], R142(0,DNP)→I3C2_PUR[J50.3, R778(1.5K)→I3C2_SDA], R2160(0)→ECAT_LINK1[J32.14, R1172(4.7K)→PHY4_VDD33, R1173(4.7K,DNP)→GND, U123.LED1_PHYAD1] |
| GPIO_AD_18 | K16 | GPIO_AD_18 | J70.5, R120(0)→I3C2_SCL[J47.A7, J50.1, R776(75.0K)→VCC_I3C, R783(4.7K)→SENSOR_3V3, R784(0)→N103834887, R798(4.7K)→SENSOR_3V3, U46.SCL, U48.SCL], R143(0)→BT_WAKE_B_3V3[R677(0)→N101734503], R724(0)→N102052693[J41.B6] |
| GPIO_AD_19 | L13 | GPIO_AD_19 | J70.6, R122(0)→I3C2_SDA[J47.A8, J50.2, R775(75.0K)→VCC_I3C, R778(1.5K)→I3C2_PUR, R782(4.7K)→SENSOR_3V3, R785(0)→N103834897, R801(4.7K)→SENSOR_3V3, U46.SDA, U48.SDA], R726(0)→N102052856[J41.B5] |
| GPIO_AD_20 | K13 | BT_PCM_RXD | R699(0,DNP)→N102898941[U44.B4] |
| GPIO_AD_21 | K15 | GPIO_AD_21 | R1049(0,DNP)→N102051892[R746(100), R747(0,DNP)→GPIO_AD_06], R1089(0)→BT_PCM_TXD[U43.A4] |
| GPIO_AD_22 | K12 | GPIO_AD_22 | R1051(0,DNP)→N102051907[R753(100)], R1090(0)→BT_PCM_BCLK[J80.2, U43.A5] |
| GPIO_AD_23 | K14 | BT_PCM_SYNC | J81.2, U43.A6 |
| GPIO_AD_24 | M13 | ENET0_INT_B | R1236(0)→PHY0_RXD2_INTB[R1100(4.7K)→PHY0_VDD33, R1264(0,DNP)→ECAT0_RXD2, U121.RXD2_INTB] |
| GPIO_AD_25 | M15 | ENET0_RST_B | R405(0)→PHY0_RST_B[R1274(0,DNP)→ECAT0_RST_B, R408(10K)→PHY0_VDD33, U121.PHYRSTB] |
| GPIO_AD_26 | M14 | USER_LED_CTL2 | R36(2.20K) |
| GPIO_AD_27 | M16 | USER_LED_CTL1 | R35(2.20K) |
| GPIO_AD_28 | L16 | ENET2_RST_B | R1018(0)→ECAT1_RST_B[R1312(0,DNP)→PHY4_RST_B], R522(4.7K)→SENSOR_3V3, U29.~{PHYRST} |
| GPIO_AD_29 | L15 | CAN_STBY | R647(0,DNP)→N100797217[R646(10K,DNP)→SENSOR_3V3, R648(100K)→GND, U41.S], R656(0,DNP)→N103602996[R655(10K,DNP)→SENSOR_3V3, R657(100K)→GND, U42.S] |
| GPIO_AD_30 | L17 | GPIO_AD_30 | R1052(0)→NETC_ECAT_MDC[R1282(1K)→PHY4_VDD33, R2593(0)→CONN_ENET_MDC, R397(1K)→PHY0_VDD33, R453(0)→N105847333, R504(0)→PHY2_RGMII_MDC, R557(0)→PHY3_RGMII_MDC, U121.MDC, U123.MDC], R764(0,DNP)→N102051600[J44.9] |
| GPIO_AD_31 | K17 | NETC_ECAT_MDIO | R1283(1.5K)→PHY4_VDD33, R2592(0)→CONN_ENET_MDIO[J134.48], R396(1.5K)→PHY0_VDD33, R448(0)→N105847330[R446(4.7K)→PHY1_DVDD33, U125.B1], R502(0)→PHY2_RGMII_MDIO[R501(1.5K,DNP)→PHY2_DVDD33, U29.MDIO], R555(0)→PHY3_RGMII_MDIO[R554(1.5K,DNP)→PHY3_DVDD33, U34.MDIO], U121.MDIO, U123.MDIO |
| GPIO_AD_32 | J17 | GPIO_AD_32 | R124(0)→SINC2_EMCLK[U45.CLKIN], R128(0)→ENET2_INT_B[R1087(0)→GPIO_AON_19, R517(4.7K)→SENSOR_3V3, R518(0)→N103749903], R144(0)→BT_UART10_TXD[U43.A2] |
| GPIO_AD_33 | J16 | GPIO_AD_33 | R126(0)→SINC2_EMBIT[U45.DOUT], R146(0)→BT_UART10_RXD[R696(0,DNP)→N102898927], R763(0,DNP)→N102055690[R761(10.0K)→GND, R762(5.6K)] |
| GPIO_AD_34 | J15 | GPIO_AD_34 | R1042(0)→SD1_VSELECT[J135.2], R148(0)→BT_UART10_CTS[R697(0,DNP)→N102898934], R767(0,DNP)→N102054973[R765(10.0K)→GND, R766(5.6K)] |
| GPIO_AD_35 | H17 | GPIO_AD_35 | R130(0)→SINC2_MOD_CLK[TP41], R149(0)→BT_UART10_RTS[U43.A3], R735(0,DNP)→N102039036[R728(5.6K), R738(10.0K)→GND] |
| GPIO_AON_00 | F8 | GPIO_AON_00 | R708(4.7K)→BOOT_MODE[0] |
| GPIO_AON_01 | B7 | GPIO_AON_01 | R710(4.7K)→BOOT_MODE[1] |
| GPIO_AON_02 | B6 | GPIO_AON_02 | R712(4.7K)→BOOT_MODE[2] |
| GPIO_AON_03 | C8 | CAN3_RX | U42.RXD |
| GPIO_AON_04 | B4 | LPSPI1_SCK | R2152(0)→HP_DET_B[D46.A1, J101.6], R2155(0)→GPIO_BUTTON[R2154(100K,DNP)→SENSOR_3V3, SW8.2, SW8.4], R318(0)→N103789768[U13.SCLK] |
| GPIO_AON_05 | C7 | LPSPI1_PCS0 | R2153(0)→AUD_INT[R2145(0)→N106206024], R314(0)→N103789776[R313(10K)→SENSOR_3V3, U13.~{CS}] |
| GPIO_AON_06 | E7 | LPSPI1_SDO | R1342(0)→CAN1_TX[U41.TXD], R319(0)→N103789772[U13.SI/SIO0] |
| GPIO_AON_07 | C6 | LPSPI1_SDI | R1343(0)→CAN1_RX[U41.RXD], R315(0)→N103789794[U13.SO/SIO1] |
| GPIO_AON_08 | B1 | GPIO_AON_08 | J70.4, R723(0)→N102038516[J39.B2], R74(0)→LPUART1_TXD[R1076(100)] |
| GPIO_AON_09 | A5 | GPIO_AON_09 | J70.3, R722(0)→N102038514[J39.B1], R76(0)→LPUART1_RXD[R848(100)] |
| GPIO_AON_10 | B5 | JTAG_NTRST | J37.3, R717(10K,DNP)→SENSOR_3V3 |
| GPIO_AON_11 | A4 | JTAG_TDO | J37.13, U60.4Z |
| GPIO_AON_12 | A3 | JTAG_TDI | J37.5, R716(10K,DNP)→SENSOR_3V3 |
| GPIO_AON_13 | A2 | JTAG_TCK | J37.9, R719(10K,DNP)→GND, U60.2Z |
| GPIO_AON_14 | B2 | JTAG_TMS | J37.7, R715(10K,DNP)→SENSOR_3V3, U60.1Z |
| GPIO_AON_15 | B3 | GPIO_AON_15 | R758(0)→N102040383[J44.18], R79(0)→LPI2C2_SDA[R1026(4.7K)→SENSOR_3V3, R1032(0)→N105070844, R1321(0)→N105851215, R285(0)→I2C_SDA_ENET_ID, U369.SDA] |
| GPIO_AON_16 | C5 | GPIO_AON_16 | R759(0)→N102040397[J44.20], R80(0)→LPI2C2_SCL[R1027(4.7K)→SENSOR_3V3, R1028(0)→N105070687, R1322(0)→N105851217, R2579(0)→I2C_SCL_ENET_ID, U369.SCLK] |
| GPIO_AON_17 | D6 | GPIO_AON_17 | R1079(0)→INT1_COMBO[R1029(0,DNP)→N105070744, R1039(10K,DNP)→SENSOR_3V3], R1086(0)→DC_GPIO2[J47.B11] |
| GPIO_AON_18 | E6 | GPIO_AON_18 | R1080(0)→INT2_COMBO[R1030(0,DNP)→N105070750, R1040(10K,DNP)→SENSOR_3V3], R1085(0)→DC_INT[J47.A2], R1344(0)→CAN3_TX[U42.TXD] |
| GPIO_AON_19 | D5 | GPIO_AON_19 | R1084(0)→DC_RESET[J47.A4], R1087(0)→ENET2_INT_B[R128(0)→GPIO_AD_32, R517(4.7K)→SENSOR_3V3, R518(0)→N103749903], R81(0)→LPUART12_TXD[R1078(100), TP78, U73.2A] |
| GPIO_AON_20 | E5 | GPIO_AON_20 | R1081(0)→BT_DEV_WAKE[U43.A7], R1083(0)→DC_GPIO1[J47.A11], R82(0)→LPUART12_RXD[R1077(100), R897(10K)→SENSOR_3V3, TP77, U73.1Y] |
| GPIO_AON_21 | F6 | GPIO_AON_21 | R83(0)→SAI1_TXD[0][J100.1], R92(0)→DC_I2S1_TX_D0[J47.A9] |
| GPIO_AON_22 | C3 | GPIO_AON_22 | R84(0)→SAI1_TX_SYNC[J97.1], R93(0)→DC_I2S1_TX_SYNC[J47.B8], TP96 |
| GPIO_AON_23 | C2 | GPIO_AON_23 | R85(0)→SAI1_TX_BCLK[J98.1], R94(0)→DC_I2S1_TX_BCLK[J47.A12], TP97 |
| GPIO_AON_24 | C1 | GPIO_AON_24 | R86(0)→SAI1_MCLK[R2140(0)→N106205177], R95(0)→DC_I2S1_MCLK[J47.A1], TP98 |
| GPIO_AON_25 | D2 | GPIO_AON_25 | R87(0)→SAI1_RXD[0][J99.1], R96(0)→DC_I2S1_RX_D0[J47.A6], R97(0,DNP)→DC_I2S1_TX_D1[J47.B9], TP99 |
| GPIO_AON_26 | C4 | GPIO_AON_26 | R88(0)→SAI1_RX_BCLK[R2138(0,DNP)→N106205130], R98(0)→DC_I2S1_RX_BCLK[J47.A3], TP100 |
| GPIO_AON_27 | D3 | GPIO_AON_27 | R89(0)→SAI1_RX_SYNC[R2139(0,DNP)→N106205151], R99(0)→DC_I2S1_RX_SYNC[J47.A5], TP101 |
| GPIO_B1_00 | E13 | ENET1_RGMII_TXD0 | R883(0)→ECAT_ACT0[R885(2.20K), TP65], U27.TXD0 |
| GPIO_B1_01 | C12 | ENET1_RGMII_TXD1 | R884(0)→ECAT_ACT1[R891(2.20K), TP66], U27.TXD1 |
| GPIO_B1_02 | E12 | ENET1_RGMII_TX_EN | R882(0)→ECAT_SYNC1[R878(2.20K), TP64], U27.TXCTL |
| GPIO_B1_03 | A14 | ENET1_RGMII_TXC | R881(0)→ECAT_SYNC0[R875(2.20K), TP63], U27.TXC |
| GPIO_B1_04 | B13 | ENET1_RGMII_RXD0 | R458(0)→RXD0_RXDLY_1[R429(4.7K)→PHY1_DVDDRG, R441(4.7K,DNP)→GND, U27.RXD0/RXDLY] |
| GPIO_B1_05 | B12 | ENET1_RGMII_RXD1 | R460(0)→RXD1_TXDLY_1[R428(4.7K)→PHY1_DVDDRG, R440(4.7K,DNP)→GND, U27.RXD1/TXDLY] |
| GPIO_B1_06 | B10 | ENET1_RGMII_RX_EN | R463(0)→RXCTL_PHYAD2_1[R432(4.7K,DNP)→GND, R444(4.7K)→PHY1_DVDDRG, U27.RXCTL/PHYAD2] |
| GPIO_B1_07 | D13 | ENET1_RGMII_TXD2 | U27.TXD2 |
| GPIO_B1_08 | B14 | ENET1_RGMII_TXD3 | U27.TXD3 |
| GPIO_B1_09 | A15 | ENET1_RGMII_RXD2 | R459(0)→RXD2_PLLOFF_1[R433(4.7K,DNP)→PHY1_DVDDRG, R445(4.7K)→GND, U27.RXD2/PLLOFF] |
| GPIO_B1_10 | A13 | ENET1_RGMII_RXD3 | R461(0)→RXD3_PHYAD0_1[R430(4.7K)→PHY1_DVDDRG, R442(4.7K,DNP)→GND, U27.RXD3/PHYAD0] |
| GPIO_B1_11 | A12 | ENET1_RGMII_RXC | R462(0)→RXC_PHYAD1_1[R431(4.7K,DNP)→PHY1_DVDDRG, R443(4.7K)→GND, U27.RXC/PHYAD1] |
| GPIO_B1_12 | A11 | GPIO_B1_12 | R2639(0,DNP)→LPSPI6_CS[R2169(100)→SPI_FRM_1V8], R2643(0)→ENET1_INT_B[R2694(4.7K)→VDD_1V8, U416.Y] |
| GPIO_B1_13 | B11 | GPIO_B1_13 | R2640(0,DNP)→LPSPI6_CLK[R2168(100)→BT_DEV_WAKE_1V8], R2644(0)→ENET1_RST_B[R2684(10K)→VDD_1V8, U410.A] |
| GPIO_B2_00 | E9 | GPIO_B2_00 | R111(0)→ENET3_INT_B[R2697(4.7K)→FLASH_VCC, U418.Y], R125(0,DNP)→DC_I2S4_MCLK[J48.A1], R2641(0,DNP)→LPSPI6_SDI[R2166(100)→SPI_RXD_1V8] |
| GPIO_B2_01 | E10 | GPIO_B2_01 | R114(0)→ENET3_RST_B[R2696(10K)→FLASH_VCC, U417.A], R127(0,DNP)→DC_I2S4_TX_BCLK[J48.A2], R2642(0,DNP)→LPSPI6_SDO[R2635(100)→SPI_TXD_1V8], R958(0)→ECAT0_RST_B[R1274(0,DNP)→PHY0_RST_B] |
| GPIO_B2_02 | C10 | GPIO_B2_02 | R115(0)→EWM_OUT_B[C15(1uF,DNP), R2101(100K)→SENSOR_3V3, U361.I], R129(0,DNP)→DC_I2S4_TX_SYNC[J48.A5], R1328(0,DNP)→CCM_ENET_REF_CLK_25M[R1331(0,DNP)→PHY0_XTAL2, R1333(0,DNP)→PHY4_XTAL2] |
| GPIO_B2_03 | D9 | GPIO_B2_03 | R117(0)→FLEXSPI1_A_D4[TP73, U11.DQ4], R131(0,DNP)→DC_I2S4_TX_D0[J48.B5] |
| GPIO_B2_04 | C9 | GPIO_B2_04 | R119(0)→FLEXSPI1_A_D5[TP74, U11.DQ5], R132(0,DNP)→DC_I2S4_RX_SYNC[J48.A4] |
| GPIO_B2_05 | A9 | GPIO_B2_05 | R121(0)→FLEXSPI1_A_D6[TP75, U11.DQ6], R133(0,DNP)→DC_I2S4_RX_BCLK[J48.A3] |
| GPIO_B2_06 | E8 | GPIO_B2_06 | R123(0)→FLEXSPI1_A_D7[TP76, U11.DQ7], R134(0,DNP)→DC_I2S4_RX_D0[J48.B4] |
| GPIO_B2_07 | A6 | FLEXSPI1_A_DQS | R298(0,DNP)→N103609386[U11.DQS], TP68 |
| GPIO_B2_08 | A7 | FLEXSPI1_A_CLK | TP67, U69.COM2 |
| GPIO_B2_09 | D10 | FLEXSPI1_A_SS0 | U69.COM1 |
| GPIO_B2_10 | A10 | FLEXSPI1_A_D0 | TP69, U70.COM1 |
| GPIO_B2_11 | B9 | FLEXSPI1_A_D1 | TP70, U70.COM2 |
| GPIO_B2_12 | A8 | FLEXSPI1_A_D2 | TP71, U71.COM1 |
| GPIO_B2_13 | B8 | FLEXSPI1_A_D3 | TP72, U71.COM2 |
| GPIO_BBSM_00 | R10 | N101209737 | D19.C, J8.3(DNP) |
| GPIO_BBSM_01 | P10 | N101209734 | D18.C, J8.4(DNP) |
| GPIO_BBSM_02 | L9 | N101210589 | D17.C, J8.5(DNP) |
| GPIO_BBSM_03 | M10 | N101210586 | D16.C, J8.6(DNP) |
| GPIO_BBSM_04 | N10 | N101210583 | D15.C, J8.7(DNP) |
| GPIO_BBSM_05 | P9 | N101210580 | D14.C, J8.8(DNP) |
| GPIO_BBSM_06 | M9 | N101210577 | D13.C, J8.9(DNP) |
| GPIO_BBSM_07 | R9 | N101210571 | D12.C, J8.10(DNP) |
| GPIO_BBSM_08 | N9 | N101210574 | D11.C, J8.11(DNP) |
| GPIO_BBSM_09 | R11 | N101210568 | D10.C, J8.12(DNP) |
| GPIO_EMC_B1_00 | H3 | GPIO_EMC_B1_00 | R151(0,DNP)→SEMC_D0[TP1066, U14.DQ0], R203(0)→GPIO_EMC_B1_00_P[U96.COM1] |
| GPIO_EMC_B1_01 | H4 | GPIO_EMC_B1_01 | R152(0,DNP)→SEMC_D1[U14.DQ1], R205(0)→GPIO_EMC_B1_01_P[U96.COM2] |
| GPIO_EMC_B1_02 | K2 | GPIO_EMC_B1_02 | R153(0,DNP)→SEMC_D2[U14.DQ2], R206(0)→GPIO_EMC_B1_02_P[U97.COM1] |
| GPIO_EMC_B1_03 | G3 | GPIO_EMC_B1_03 | R154(0,DNP)→SEMC_D3[U14.DQ3], R207(0)→GPIO_EMC_B1_03_P[U97.COM2] |
| GPIO_EMC_B1_04 | J4 | GPIO_EMC_B1_04 | R155(0,DNP)→SEMC_D4[U14.DQ4], R208(0)→GPIO_EMC_B1_04_P[U98.COM1] |
| GPIO_EMC_B1_05 | H6 | GPIO_EMC_B1_05 | R156(0,DNP)→SEMC_D5[U14.DQ5], R209(0)→GPIO_EMC_B1_05_P[U98.COM2] |
| GPIO_EMC_B1_06 | K3 | GPIO_EMC_B1_06 | R157(0,DNP)→SEMC_D6[U14.DQ6], R210(0)→GPIO_EMC_B1_06_P[U99.COM1] |
| GPIO_EMC_B1_07 | M3 | GPIO_EMC_B1_07 | R158(0,DNP)→SEMC_D7[U14.DQ7], R211(0)→GPIO_EMC_B1_07_P[U99.COM2] |
| GPIO_EMC_B1_08 | H5 | GPIO_EMC_B1_08 | R159(0,DNP)→SEMC_DM0[U14.LDQM], R212(0)→GPIO_EMC_B1_08_P[U100.COM1] |
| GPIO_EMC_B1_09 | E1 | GPIO_EMC_B1_09 | R160(0,DNP)→SEMC_A0[TP1065, U14.A0, U16.A0], R213(0)→GPIO_EMC_B1_09_P[U100.COM2] |
| GPIO_EMC_B1_10 | E3 | GPIO_EMC_B1_10 | R161(0,DNP)→SEMC_A1[U14.A1, U16.A1], R214(0)→GPIO_EMC_B1_10_P[U101.COM1] |
| GPIO_EMC_B1_11 | F2 | GPIO_EMC_B1_11 | R162(0,DNP)→SEMC_A2[U14.A2, U16.A2], R215(0)→GPIO_EMC_B1_11_P[U101.COM2] |
| GPIO_EMC_B1_12 | G6 | GPIO_EMC_B1_12 | R959(0)→SEMC_A3[U14.A3, U16.A3], R960(0,DNP)→ECAT0_RXER[R1261(0,DNP)→PHY0_RXER%2FFXEN] |
| GPIO_EMC_B1_13 | F3 | GPIO_EMC_B1_13 | R163(0,DNP)→SEMC_A4[U14.A4, U16.A4], R216(0)→ENET2_RGMII_RX_EN[R516(0)→RXCTL_PHYAD2_2] |
| GPIO_EMC_B1_14 | G5 | GPIO_EMC_B1_14 | R1229(0)→SEMC_A5[U14.A5, U16.A5], R1231(0,DNP)→ENET3_MII_CRS[R1271(0,DNP)→PHY0_CRS_DV] |
| GPIO_EMC_B1_15 | G2 | GPIO_EMC_B1_15 | R1230(0)→SEMC_A6[U14.A6, U16.A6], R1232(0,DNP)→ENET3_MII_COL[R1273(0,DNP)→PHY0_COL] |
| GPIO_EMC_B1_16 | H1 | GPIO_EMC_B1_16 | R164(0,DNP)→SEMC_A7[U14.A7, U16.A7], R217(0)→ENET2_RGMII_RXD0[R514(0)→RXD0_RXDLY_2] |
| GPIO_EMC_B1_17 | E2 | GPIO_EMC_B1_17 | R165(0,DNP)→SEMC_A8[U14.A8, U16.A8], R218(0)→ENET2_RGMII_RXD1[R511(0)→RXD1_TXDLY_2] |
| GPIO_EMC_B1_18 | D1 | GPIO_EMC_B1_18 | R166(0)→SEMC_A9[U14.A9, U16.A9] |
| GPIO_EMC_B1_19 | F4 | GPIO_EMC_B1_19 | R167(0)→SEMC_A11[U14.A11, U16.A11] |
| GPIO_EMC_B1_20 | G1 | SEMC_A12 | U14.A12, U16.A12 |
| GPIO_EMC_B1_21 | K4 | GPIO_EMC_B1_21 | R168(0,DNP)→SEMC_BA0[TP1067, U14.BS0, U16.BS0], R219(0)→ENET2_RGMII_RXC[R515(0)→RXC_PHYAD1_2] |
| GPIO_EMC_B1_22 | L3 | GPIO_EMC_B1_22 | R169(0,DNP)→SEMC_BA1[U14.BS1, U16.BS1], R220(0)→ENET2_RGMII_RXD2[R512(0)→RXD2_PLLOFF_2] |
| GPIO_EMC_B1_23 | F1 | GPIO_EMC_B1_23 | R170(0,DNP)→SEMC_A10[U14.A10/AP, U16.A10/AP], R221(0)→ENET2_RGMII_RXD3[R513(0)→RXD3_PHYAD0_2] |
| GPIO_EMC_B1_24 | P2 | GPIO_EMC_B1_24 | R171(0,DNP)→SEMC_CAS[U14.~{CAS}, U16.~{CAS}], R222(0)→ENET2_RGMII_TXD3[U29.TXD3] |
| GPIO_EMC_B1_25 | N3 | GPIO_EMC_B1_25 | R172(0,DNP)→SEMC_RAS[U14.~{RAS}, U16.~{RAS}], R223(0)→ENET2_RGMII_TXD2[U29.TXD2] |
| GPIO_EMC_B1_26 | N4 | GPIO_EMC_B1_26 | R173(0,DNP)→SEMC_CLK[R327(0)→N101094010, R337(0)→N101094248], R224(0)→GPIO_EMC_B1_26_P[U106.COM1] |
| GPIO_EMC_B1_27 | J3 | GPIO_EMC_B1_27 | R174(0,DNP)→SEMC_CKE[R331(100K,DNP)→GND, R338(100K,DNP)→GND, U14.CKE, U16.CKE], R225(0)→GPIO_EMC_B1_27_P[U106.COM2] |
| GPIO_EMC_B1_28 | F5 | GPIO_EMC_B1_28 | R175(0,DNP)→SEMC_WE[U14.~{WE}, U16.~{WE}], R226(0)→GPIO_EMC_B1_28_P[U103.COM1] |
| GPIO_EMC_B1_29 | E4 | GPIO_EMC_B1_29 | R176(0,DNP)→SEMC_CS0[R320(4.7K,DNP)→SDRAM_3V3, R336(4.7K,DNP)→SDRAM_3V3, U14.~{CS}, U16.~{CS}], R227(0)→GPIO_EMC_B1_29_P[U103.COM2] |
| GPIO_EMC_B1_30 | H2 | GPIO_EMC_B1_30_P | R177(0,DNP)→SEMC_D8[U14.DQ8], R2114(0)→FLEXSPI2_B_D3[U15.DQ7], R2116(0,DNP)→ECAT1_RXD0[R1300(0,DNP)→PHY4_RXD0] |
| GPIO_EMC_B1_31 | J2 | GPIO_EMC_B1_31_P | R178(0,DNP)→SEMC_D9[U14.DQ9], R2115(0)→FLEXSPI2_B_D2[U15.DQ6], R2117(0,DNP)→ECAT1_RXD1[R1302(0,DNP)→PHY4_RXD1] |
| GPIO_EMC_B1_32 | J1 | GPIO_EMC_B1_32_P | R179(0,DNP)→SEMC_D10[U14.DQ10], R2118(0)→FLEXSPI2_B_D1[U15.DQ5], R2120(0,DNP)→ECAT1_RX_DV[R1298(0,DNP)→PHY4_RXDV] |
| GPIO_EMC_B1_33 | K1 | GPIO_EMC_B1_33_P | R180(0,DNP)→SEMC_D11[U14.DQ11], R2119(0)→FLEXSPI2_B_D0[U15.DQ4], R2121(0,DNP)→ECAT1_RXER[R1299(0,DNP)→PHY4_RXER%2FFXEN] |
| GPIO_EMC_B1_34 | L2 | GPIO_EMC_B1_34_P | R181(0,DNP)→SEMC_D12[U14.DQ12], R2122(0)→FLEXSPI2_B_CLK[U15.~{CK}], R2124(0,DNP)→ECAT1_RXD2[R1301(0,DNP)→PHY4_RXD2_INTB] |
| GPIO_EMC_B1_35 | L1 | GPIO_EMC_B1_35_P | R182(0,DNP)→SEMC_D13[U14.DQ13], R2123(0)→FLEXSPI2_A_D0[U15.DQ0], R2125(0,DNP)→ECAT1_RXD3[R1303(0,DNP)→PHY4_RXD3] |
| GPIO_EMC_B1_36 | M1 | GPIO_EMC_B1_36_P | R183(0,DNP)→SEMC_D14[U14.DQ14], R2126(0)→FLEXSPI2_A_D1[U15.DQ1], R2128(0,DNP)→ECAT1_TXD3[R1310(0,DNP)→PHY4_TXD3] |
| GPIO_EMC_B1_37 | N1 | GPIO_EMC_B1_37_P | R184(0,DNP)→SEMC_D15[U14.DQ15], R2127(0)→FLEXSPI2_A_D2[U15.DQ2], R2129(0,DNP)→ECAT1_TXD2[R1308(0,DNP)→PHY4_TXD2] |
| GPIO_EMC_B1_38 | M2 | GPIO_EMC_B1_38_P | R185(0,DNP)→SEMC_DM1[U14.UDQM], R2130(0)→FLEXSPI2_A_D3[U15.DQ3], R2132(0,DNP)→ECAT1_RXCLK[R1297(0,DNP)→PHY4_RXC] |
| GPIO_EMC_B1_39 | P1 | GPIO_EMC_B1_39_P | R186(0,DNP)→N101224368, R332(0)→FLEXSPI2_A_SS0[U15.~{CS}] |
| GPIO_EMC_B1_40 | N2 | GPIO_EMC_B1_40_P | R187(0,DNP)→SEMC_RDY[TP14], R2133(0,DNP)→ENET2_MII_CRS[R1309(0,DNP)→PHY4_CRS_DV], R333(0)→FLEXSPI2_A_DQS[U15.RWDS] |
| GPIO_EMC_B1_41 | R1 | GPIO_EMC_B1_41_P | R1169(0,DNP)→ENET2_MII_COL[R1311(0,DNP)→PHY4_COL], R188(0,DNP)→SEMC_CSX0[TP15], R2131(0)→FLEXSPI2_A_CLK[U15.CK] |
| GPIO_EMC_B2_00 | N5 | SEMC_D16 | U16.DQ0 |
| GPIO_EMC_B2_01 | R2 | SEMC_D17 | U16.DQ1 |
| GPIO_EMC_B2_02 | P5 | GPIO_EMC_B2_02 | R1329(0,DNP)→SEMC_D18[U16.DQ2], R1330(0,DNP)→CCM_CLKO1_25M[R1332(0,DNP)→PHY0_XTAL2, R1334(0,DNP)→PHY4_XTAL2] |
| GPIO_EMC_B2_03 | T5 | GPIO_EMC_B2_03 | R2594(0,DNP)→SEMC_D19[U16.DQ3], R2596(0)→ENET4_CARD_DET_B[J134.5] |
| GPIO_EMC_B2_04 | R3 | GPIO_EMC_B2_04 | R2595(0,DNP)→SEMC_D20[U16.DQ4], R2597(0)→ENET4_GPIO[R284(0,DNP)→WAKE_IN_OUT, TP1061] |
| GPIO_EMC_B2_05 | T4 | GPIO_EMC_B2_05 | R189(0,DNP)→SEMC_D21[U16.DQ5], R228(0)→ENET0_TXD0[R1237(0)→PHY0_TXD0] |
| GPIO_EMC_B2_06 | T6 | GPIO_EMC_B2_06 | R190(0,DNP)→SEMC_D22[U16.DQ6], R229(0)→ENET0_TXD1[R1238(0)→PHY0_TXD1] |
| GPIO_EMC_B2_07 | T7 | GPIO_EMC_B2_07 | R191(0,DNP)→SEMC_D23[U16.DQ7], R230(0)→ENET0_TXEN[R1239(0)→PHY0_TXEN, R2620(0,DNP)→ENET4_TXER] |
| GPIO_EMC_B2_08 | U4 | GPIO_EMC_B2_08 | R192(0,DNP)→SEMC_DM2[U16.LDQM], R231(0)→ENET0_TX_REF_CLK[R1240(0)→PHY0_TXC, R2603(0,DNP)→ENET4_RGMII_RXC] |
| GPIO_EMC_B2_09 | U5 | GPIO_EMC_B2_09 | R193(0,DNP)→SEMC_D24[U16.DQ8], R232(0)→ENET0_RXD0[R1233(0)→PHY0_RXD0, R2604(0,DNP)→ENET4_RGMII_RXD3] |
| GPIO_EMC_B2_10 | U6 | GPIO_EMC_B2_10 | R194(0,DNP)→SEMC_D25[U16.DQ9], R233(0)→ENET0_RXD1[R1234(0)→PHY0_RXD1, R2605(0,DNP)→ENET4_RGMII_RXD2] |
| GPIO_EMC_B2_11 | P6 | GPIO_EMC_B2_11 | R195(0,DNP)→SEMC_D26[U16.DQ10], R234(0)→ENET0_CRS_DV[R1122(0)→PHY0_CRS_DV, R2606(0,DNP)→ENET4_RGMII_TXD3] |
| GPIO_EMC_B2_12 | R5 | GPIO_EMC_B2_12 | R196(0,DNP)→SEMC_D27[U16.DQ11], R235(0)→ENET0_RXER[R1235(0)→PHY0_RXER%2FFXEN, R2607(0,DNP)→ENET4_RGMII_TXD2] |
| GPIO_EMC_B2_13 | R6 | GPIO_EMC_B2_13 | R198(0,DNP)→SEMC_D28[U16.DQ12], R238(0)→ENET4_TXD0[R1295(0)→PHY4_TXD0, R2608(0,DNP)→ENET4_RGMII_TXD0] |
| GPIO_EMC_B2_14 | N8 | GPIO_EMC_B2_14 | R200(0,DNP)→SEMC_D29[U16.DQ13], R240(0)→ENET4_TXD1[R1296(0)→PHY4_TXD1, R2609(0,DNP)→ENET4_RGMII_TXD1] |
| GPIO_EMC_B2_15 | R4 | GPIO_EMC_B2_15 | R201(0,DNP)→SEMC_D30[U16.DQ14], R242(0)→ENET4_TXEN[R1294(0)→PHY4_TXEN, R2610(0,DNP)→ENET4_RGMII_TX_EN] |
| GPIO_EMC_B2_16 | R7 | GPIO_EMC_B2_16 | R202(0,DNP)→SEMC_D31[U16.DQ15], R244(0)→ENET4_TX_REF_CLK[R1293(0)→PHY4_TXC, R2611(0,DNP)→ENET4_RGMII_TXC] |
| GPIO_EMC_B2_17 | U7 | GPIO_EMC_B2_17 | R204(0,DNP)→SEMC_DM3[U16.UDQM], R246(0)→ENET4_RXD0[R1290(0)→PHY4_RXD0, R2612(0,DNP)→ENET4_RGMII_RXD0] |
| GPIO_EMC_B2_18 | P8 | GPIO_EMC_B2_18 | R248(0)→ENET4_RXD1[R1291(0)→PHY4_RXD1, R2613(0,DNP)→ENET4_RGMII_RXD1], TP13 |
| GPIO_EMC_B2_19 | U8 | GPIO_EMC_B2_19 | R250(0)→ENET4_CRS_DV[R1289(0)→PHY4_CRS_DV, R2614(0,DNP)→ENET4_RGMII_RX_EN] |
| GPIO_EMC_B2_20 | R8 | GPIO_EMC_B2_20 | R252(0)→ENET4_RXER[R1292(0)→PHY4_RXER%2FFXEN, R2615(0,DNP)→ENET4_RXER_DC] |
| GPIO_SD_B1_00 | B16 | GPIO_SD_B1_00 | J62.3, R64(10K)→NVCC_SD, R751(0)→N102040312[J44.6], TP94, U63.COM1 |
| GPIO_SD_B1_01 | D15 | GPIO_SD_B1_01 | J62.4, R757(0)→N102040310[J44.12], TP95, U63.COM2 |
| GPIO_SD_B1_02 | D14 | GPIO_SD_B1_02 | J62.6, R65(10K)→NVCC_SD, R755(0)→N102040308[J44.8], U64.COM1 |
| GPIO_SD_B1_03 | C15 | GPIO_SD_B1_03 | J62.5, R756(0)→N102040306[J44.10], U64.COM2 |
| GPIO_SD_B1_04 | B15 | GPIO_SD_B1_04 | U65.COM1 |
| GPIO_SD_B1_05 | A16 | GPIO_SD_B1_05 | U65.COM2 |
| GPIO_SD_B2_00 | H15 | FLEXSPI1_B_D4 | J71.21 |
| GPIO_SD_B2_01 | H14 | FLEXSPI1_B_D5 | J71.22 |
| GPIO_SD_B2_02 | G17 | FLEXSPI1_B_D6 | J71.25 |
| GPIO_SD_B2_03 | G13 | FLEXSPI1_B_D7 | J71.26 |
| GPIO_SD_B2_04 | G15 | N100526107 | TP12 |
| GPIO_SD_B2_05 | E15 | N106348035 | R2157(0)→FLEXSPI1_B_DQS[J71.10] |
| GPIO_SD_B2_06 | F15 | FLEXSPI1_B_SS0 | U66.COM1 |
| GPIO_SD_B2_07 | E14 | FLEXSPI1_B_CLK | U66.COM2 |
| GPIO_SD_B2_08 | F14 | FLEXSPI1_B_D0 | U67.COM1 |
| GPIO_SD_B2_09 | F16 | FLEXSPI1_B_D1 | U67.COM2 |
| GPIO_SD_B2_10 | G16 | FLEXSPI1_B_D2 | U68.COM1 |
| GPIO_SD_B2_11 | F17 | FLEXSPI1_B_D3 | U68.COM2 |
| ADC_VREFH | H16 | VDD_VREFH | J10.1 |
| CLK1_N | T15 | N101213128 | TP11 |
| CLK1_P | U15 | N101213130 | TP10 |
| DAC_OUT | J12 | N101213146 | D20.C, TP9 |
| DCDC_1P8 | M4 | N103598440 | J77.1, R58(0.005,DNP)→DCDC_1V8_OUT |
| DCDC_IN_1 | M5 | MCU_DCDC_IN | J12.2, R53(4.7K,DNP), R54(0.005,DNP)→SENSOR_3V3, R56(30K) |
| DCDC_IN_2 | M6 | MCU_DCDC_IN | J12.2, R53(4.7K,DNP), R54(0.005,DNP)→SENSOR_3V3, R56(30K) |
| DCDC_IN_3 | M7 | MCU_DCDC_IN | J12.2, R53(4.7K,DNP), R54(0.005,DNP)→SENSOR_3V3, R56(30K) |
| DCDC_IN_4 | M8 | MCU_DCDC_IN | J12.2, R53(4.7K,DNP), R54(0.005,DNP)→SENSOR_3V3, R56(30K) |
| DCDC_IN_Q | L7 | MCU_DCDC_IN | J12.2, R53(4.7K,DNP), R54(0.005,DNP)→SENSOR_3V3, R56(30K) |
| DCDC_LP_1 | T1 | N101211864 | L5(4.7uH) |
| DCDC_LP_2 | T2 | N101211864 | L5(4.7uH) |
| DCDC_LP_3 | T3 | N101211864 | L5(4.7uH) |
| DCDC_LP_4 | U3 | N101211864 | L5(4.7uH) |
| DCDC_LP_5 | U2 | N101211864 | L5(4.7uH) |
| DCDC_MODE | L6 | N103596184 | R53(4.7K,DNP)→MCU_DCDC_IN, R55(4.7K)→GND |
| DCDC_PSWITCH | L5 | N101211894 | R56(30K)→MCU_DCDC_IN, R57(0,DNP)→GND |
| DCDC_SENSE | L8 | N101211681 | R2161(0)→VDD_SOC_IN |
| NVCC_AON | F7 | SENSOR_3V3 | power rail (206 pins) |
| NVCC_BBSM | U11 | NVCC_BBSM | J8.1(DNP), R31(100K,DNP)→ONOFF, R37(100K), R42(100K,DNP)→POR_PIN_RST_B, R44(100K)→PMIC_ON_REQ, R47(0)→VDD_BBSM_ANA |
| NVCC_EMC1_1 | J5 | SENSOR_3V3 | power rail (206 pins) |
| NVCC_EMC1_2 | J6 | SENSOR_3V3 | power rail (206 pins) |
| NVCC_EMC1_3 | K5 | SENSOR_3V3 | power rail (206 pins) |
| NVCC_EMC2_1 | N7 | SENSOR_3V3 | power rail (206 pins) |
| NVCC_EMC2_2 | N6 | SENSOR_3V3 | power rail (206 pins) |
| NVCC_GPIO1_1 | E11 | VDD_1V8 | power rail (32 pins) |
| NVCC_GPIO1_2 | D11 | VDD_1V8 | power rail (32 pins) |
| NVCC_GPIO2_1 | F9 | FLASH_VCC | power rail (46 pins) |
| NVCC_GPIO2_2 | F10 | FLASH_VCC | power rail (46 pins) |
| NVCC_GPIO_AD_1 | L12 | SENSOR_3V3 | power rail (206 pins) |
| NVCC_GPIO_AD_2 | M11 | SENSOR_3V3 | power rail (206 pins) |
| NVCC_SD1 | C13 | N100526140 | R71(0)→NVCC_SD[R24(464K), R25(243K), R64(10K)→GPIO_SD_B1_00, R65(10K)→GPIO_SD_B1_02, TP7, U5.OUT] |
| NVCC_SD2_1 | H12 | FLASH_VCC | power rail (46 pins) |
| NVCC_SD2_2 | H13 | FLASH_VCC | power rail (46 pins) |
| ONOFF | U10 | ONOFF | R31(100K,DNP)→NVCC_BBSM, SW2.2, SW2.4 |
| PMIC_ON_REQ | U9 | PMIC_ON_REQ | R15(10K), R44(100K)→NVCC_BBSM |
| PMIC_STBY_REQ | T9 | N101209892 | TP8 |
| POR_B | T10 | POR_PIN_RST_B | D26.A, J88.2, J89.2, J90.2, J91.2, J92.2, R2102(100K)→VDD_1V8, R42(100K,DNP)→NVCC_BBSM, U361.I |
| RTC_XTALI | T13 | N101209809 | Y1.1 |
| RTC_XTALO | U13 | N101209834 | Y1.2 |
| TEST_MODE | T11 | GND | power rail (889 pins) |
| USB1_DN | E16 | OTG1_DN | L16.2, R623(0,DNP)→N99833038[J33.D-, L16.1, U38.DM] |
| USB1_DP | E17 | OTG1_DP | L16.3, R628(0,DNP)→N99833048[J33.D+, L16.4, U38.DP] |
| USB1_VBUS | D17 | 5V_USB_OTG1 | D41.A, L15(300Ohms@100MHz), U37.VBUS1, U37.VBUS2, U37.VBUS3 |
| USB2_DN | C16 | OTG2_DN | L19.2, R634(0,DNP)→N100169943[J68.D-, L19.1, U40.DM], R691(0,DNP)→N101733777[L21.3] |
| USB2_DP | C17 | OTG2_DP | L19.3, R637(0,DNP)→N100169951[J68.D+, L19.4, U40.DP], R690(0,DNP)→N101733775[L21.2] |
| USB2_VBUS | D16 | 5V_USB_OTG2 | D42.A, L18(300Ohms@100MHz), U39.VBUS1, U39.VBUS2, U39.VBUS3 |
| VDDA_1P0 | N11 | VDDA_1P0 |  |
| VDDA_1P8_IN | M12 | ADC_1V8_IN | L4(120 Ohm), R1339(10K) |
| VDDA_ADC_1P8 | J13 | ADC_1V8_IN | L4(120 Ohm), R1339(10K) |
| VDDA_ADC_3P3 | J14 | N101210175 | L3(120 Ohm)→VDDA_ADC_3P3 |
| VDD_AON_ANA | P12 | VDD_AON_ANA | J11.3 |
| VDD_AON_DIG | P11 | VDD_AON_DIG |  |
| VDD_AON_IN | U14 | VDD_AON_IN | J9.2, R52(0.005,DNP)→VDD_AON_3V3 |
| VDD_BBSM_ANA | R12 | VDD_BBSM_ANA | R47(0)→NVCC_BBSM[J8.1(DNP), R31(100K,DNP)→ONOFF, R37(100K), R42(100K,DNP)→POR_PIN_RST_B, R44(100K)→PMIC_ON_REQ] |
| VDD_BBSM_IN | U12 | VDD_BBSM_IN | J6.2, R41(0.005,DNP) |
| VDD_SOC_1 | H10 | VDD_SOC_IN | J14.1, R2161(0)→N101211681, R59(0.005,DNP) |
| VDD_SOC_2 | H8 | VDD_SOC_IN | J14.1, R2161(0)→N101211681, R59(0.005,DNP) |
| VDD_SOC_3 | H9 | VDD_SOC_IN | J14.1, R2161(0)→N101211681, R59(0.005,DNP) |
| VDD_SOC_4 | J10 | VDD_SOC_IN | J14.1, R2161(0)→N101211681, R59(0.005,DNP) |
| VDD_SOC_5 | J8 | VDD_SOC_IN | J14.1, R2161(0)→N101211681, R59(0.005,DNP) |
| VDD_SOC_6 | J9 | VDD_SOC_IN | J14.1, R2161(0)→N101211681, R59(0.005,DNP) |
| VDD_SOC_7 | K10 | VDD_SOC_IN | J14.1, R2161(0)→N101211681, R59(0.005,DNP) |
| VDD_USB_1P8 | B17 | VDD_USB_1P8 | L6(120 Ohm,DNP)→DCDC_1V8_OUT, L7(120 Ohm)→VDD_1V8 |
| VDD_USB_3P3 | G12 | VDD_USB_3P3 | L8(120 Ohm)→SENSOR_3V3 |
| WAKEUP | T8 | WAKEUP | SW4.2, SW4.4 |
| XTALI | U16 | N101343693 | R62(1M,DNP), Y2.3 |
| XTALO | T16 | N101346492 | R62(1M,DNP), Y2.1 |

## Subsystems

### FlexSPI1 NOR flash (sheet 9)

Port A, U6 bank GPIO_B2 (NVCC_GPIO2 = FLASH_VCC = 1.8 V):

| Signal | U6 pad (ball) | Switch | A side (SEL=0): U12 W25Q128JW | B side (SEL=1): U11 MT35XU512 |
|---|---|---|---|---|
| FLEXSPI1_A_SS0 | GPIO_B2_09 (D10) | U69 COM1 | U12.1 ~CE (R290 10k to FLASH_VCC) | U11 C2 ~S via R296 (0R, DNP) |
| FLEXSPI1_A_CLK | GPIO_B2_08 (A7), TP67 | U69 COM2 | U12.6 SCK | U11 B2 C via R297 (0R, DNP) |
| FLEXSPI1_A_D0 | GPIO_B2_10 (A10) | U70 COM1 | U12.5 SI/IO0 | U11 D3 DQ0 |
| FLEXSPI1_A_D1 | GPIO_B2_11 (B9) | U70 COM2 | U12.2 SO/IO1 | U11 D2 DQ1 |
| FLEXSPI1_A_D2 | GPIO_B2_12 (A8) | U71 COM1 | U12.3 ~WP/IO2 (R292 33k DNP) | U11 C4 DQ2 |
| FLEXSPI1_A_D3 | GPIO_B2_13 (B8) | U71 COM2 | U12.7 ~HOLD/~RESET/IO3 (R291 33k DNP) | U11 D4 DQ3 |
| FLEXSPI1_A_D4..D7 | GPIO_B2_03..06 (D9, C9, A9, E8) | none (R117/R119/R121/R123 0R fitted) | - | U11 D5, E3, E2, E1 |
| FLEXSPI1_A_DQS | GPIO_B2_07 (A6), TP68 | none | - | U11 C3 via R298 (0R, DNP) |

- Switch control: U69/U70/U71 SEL = QSPI0_OCT1_SEL_A, from J75 pin 2 (pin 1 = SENSOR_3V3, pin 3 = GND). ~EN = OE_FLEXSPI1_A_EN, from J59 pin 2. Both default 2-3 (PDF p.9), so SEL=0 and the switches are enabled. "SEL_0 COM to A Port, SEL_1 COM to B Port" (PDF p.9).
- The PDF p.6 note says: "Floating FlexSPI_DQS PIN for QSPI Flash RW @133MHz". GPIO_B2_07 has only TP68 by default.
- PDF p.9 note for U11: "Share the same package with S27KS0641DPBHI023 (if HYPERRAM is used, DNP R299/R303, Mount R308/R312)".
- GPIO_B2_03..06 also have DNP options to the audio-aux connector J48 (DC_I2S4_*).

Port B, U6 bank GPIO_SD_B2 (NVCC_SD2 = FLASH_VCC = 1.8 V):

| Signal | U6 pad (ball) | Switch | A side: U10 W25Q128JW | B side: J71 flash daughter card |
|---|---|---|---|---|
| FLEXSPI1_B_SS0 | GPIO_SD_B2_06 (F15) | U66 COM1 | U10.1 ~CE (R270 10k) | J71.9 (R1091 10k) |
| FLEXSPI1_B_CLK | GPIO_SD_B2_07 (E14) | U66 COM2 | U10.6 SCK | J71.5, J71.6 |
| FLEXSPI1_B_D0..D3 | GPIO_SD_B2_08..11 (F14, F16, G16, F17) | U67, U68 | U10.5, .2, .3, .7 (R264/R266 33k DNP) | J71.13, 14, 17, 18 |
| FLEXSPI1_B_D4..D7 | GPIO_SD_B2_00..03 (H15, H14, G17, G13) | none | - | J71.21, 22, 25, 26 |
| FLEXSPI1_B_DQS | GPIO_SD_B2_05 (E15) via R2157 | none | - | J71.10 |
| - | GPIO_SD_B2_04 (G15) | - | TP12 only | - |

- U66-U68 SEL = QSPI0_OCT1_SEL_B = GPIO_AD_04 (P15) through R904. GPIO_AD_04 is also DMIC_DATA3, and J41/J45/J69 header lines. ~EN = J58 pin 2 (default 2-3 = enabled).
- J71 pin 1: R1093 10k to FLASH_VCC; R1094 (DNP) to OCT_FLASH_RST_B. J71.2 = FDC_ECC (TP50). J71.3/4/27/28 = FLASH_VCC.

### LPSPI flash U13 (sheet 10)

| U13 pin | Net | U6 pad (ball) | Shared on the same pad (fitted 0R) |
|---|---|---|---|
| 6 SCLK | LPSPI1_SCK via R318 | GPIO_AON_04 (B4) | HP_DET_B (R2152, J101), GPIO_BUTTON (R2155, SW8) |
| 1 ~CS | LPSPI1_PCS0 via R314 (R313 10k pull-up) | GPIO_AON_05 (C7) | AUD_INT (R2153, U369 GPIO6) |
| 5 SI | LPSPI1_SDO via R319 | GPIO_AON_06 (E7) | CAN1_TX (R1342, U41) |
| 2 SO | LPSPI1_SDI via R315 | GPIO_AON_07 (C6) | CAN1_RX (R1343, U41) |

- ~WP and ~HOLD have 10k pull-ups (R317, R316). VCC = SENSOR_3V3.

### SDRAM and HyperRAM (sheet 11)

- HyperRAM U15 W956A8MBYA5K is fitted and connected by default. This matches the rev C note "Change HyperRAM to be enabled and disable SDRAM by default" (PDF p.1).

| U15 pin | Net | U6 pad (ball) | Option resistor |
|---|---|---|---|
| A3 ~CS | FLEXSPI2_A_SS0 | GPIO_EMC_B1_39 (P1) | R332 |
| B2 CK | FLEXSPI2_A_CLK | GPIO_EMC_B1_41 (R1) | R2131 |
| B1 ~CK | FLEXSPI2_B_CLK | GPIO_EMC_B1_34 (L2) | R2122 |
| C3 RWDS | FLEXSPI2_A_DQS | GPIO_EMC_B1_40 (N2) | R333 |
| D3, D2, C4, D4 DQ0-3 | FLEXSPI2_A_D0..D3 | GPIO_EMC_B1_35, 36, 37, 38 (L1, M1, N1, M2) | R2123, R2126, R2127, R2130 |
| D5, E3, E2, E1 DQ4-7 | FLEXSPI2_B_D0..D3 | GPIO_EMC_B1_33, 32, 31, 30 (K1, J1, J2, H2) | R2119, R2118, R2115, R2114 |
| A4 ~RESET | - | - | R335 10k to SENSOR_3V3 (no MCU control) |

- SDRAM U14/U16 W9825G6KH are in the BOM without DNP. Most SEMC links are DNP: R151-R165, R168-R188, R189-R204, R1329, R2594, R2595. Fitted SEMC links: R959 (SEMC_A3), R1229 (A5), R1230 (A6), R166 (A9), R167 (A11). SEMC_A12 (GPIO_EMC_B1_20) and SEMC_D16/D17 (GPIO_EMC_B2_00/01) connect directly. The PDF p.7 note says: "SEMC_DQS PIN need floating for SDRAM RW @200MHz".

### SD card (sheet 8)

| Signal | U6 pad (ball) | Switch | B side (SEL=1): SD card J15 | A side (SEL=0): M.2 SDIO |
|---|---|---|---|---|
| CMD | GPIO_SD_B1_00 (B16), R64 10k to NVCC_SD | U63 COM1 | J15.3 SD1_CMD | WIFI_SDIO_CMD (J36.11) |
| CLK | GPIO_SD_B1_01 (D15) | U63 COM2 | J15.5 via R258 | WIFI_SDIO_CLK (J36.9) |
| D0 | GPIO_SD_B1_02 (D14), R65 10k to NVCC_SD | U64 COM1 | J15.7 | WIFI_SDIO_D0 (J36.13) |
| D1 | GPIO_SD_B1_03 (C15) | U64 COM2 | J15.8 | J36.15 |
| D2 | GPIO_SD_B1_04 (B15) | U65 COM1 | J15.1 | J36.17 |
| D3 | GPIO_SD_B1_05 (A16) | U65 COM2 | J15.2 (R260 100k to GND) | J36.19 |
| CD | GPIO_AD_15 (N16) via R140, R257 | - | J15.9 DETECT, R256 10k pull-up | - |
| Power enable | GPIO_AD_14 (N14) via R139, R29 (SD_PWREN_B) | - | Q6 to VSD_3V3. Low or floating = on. | - |
| VSELECT | GPIO_AD_34 (J15) via R1042, J135 | - | Q5 to U5 divider: NVCC_SD 3.3 V or 1.8 V | - |

- SEL = SDIO0_SD1_SEL from J76 (default 1-2 = SENSOR_3V3, so SD card). ~EN = J57 (default 2-3 = enabled) (PDF p.8).
- GPIO_SD_B1_00..03 also go to J62 pins 3-6 (direct) and J44 (fitted 0R). So J62 shares the SD bus.
- PDF p.23 note: "To apply M.2 based card, need put on J5 to switch SDIO signals as 1.8V".

### Ethernet

Overview:

| Port | PHY | Interface | U6 pins | RJ45 | 25 MHz | PHY address (derived) | Default use (PDF p.31 use case 1) |
|---|---|---|---|---|---|---|---|
| ENET0 / ECAT0 | U121 RTL8201FI-VC-CG | RMII (default) or MII | GPIO_EMC_B2_05..12, INT GPIO_AD_24, RST GPIO_AD_25 | J28 (7499211121A) | X4 | 2 | PHY0 RMII |
| ENET1 | U27 RTL8211FDI-CG | RGMII, 1.8 V I/O | GPIO_B1_00..11, INT GPIO_B1_12, RST GPIO_B1_13 | J29 | X1 | 5 | PHY1 RGMII |
| ENET2 | U29 RTL8211FDI-CG | RGMII, 3.3 V I/O | GPIO_EMC_B1_13, 16, 17, 21-25 direct; 26-29 via U103/U106 | J30 | X2 | 4 | PHY2 RGMII |
| ENET3 | U34 RTL8211FDI-CG | RGMII, 3.3 V I/O | GPIO_EMC_B1_00..11 via U96-U101 | J31 | X3 | 7 | PHY3 RGMII |
| ENET4 / ECAT1 | U123 RTL8201FI-VC-CG | RMII (default) or MII | GPIO_EMC_B2_13..20, INT GPIO_AD_12, RST GPIO_AD_13 | J32 (7499211121A) | X6 | 3 | PHY4 RMII |
| ENET4 daughter card | J134 (QSH-030) | RGMII/MII/RMII | GPIO_EMC_B2_08..20 via DNP options R2603-R2615 | - | - | - | Not connected by default |

- PHY addresses come from the strap resistors (fitted pull-up = 1, fitted pull-down = 0). The bit order is PHYAD[2:0] for RTL8211F and PHYAD[1:0] for RTL8201F. The PDF p.15/p.19 note for RTL8201F says: "Without WOL: PHY Address can be 0x00000 - 0x00011. With WOL: PHY Address only can be 0x00001 & 0x00011".
- MDIO: NETC_ECAT_MDC = GPIO_AD_30 (L17) via R1052. NETC_ECAT_MDIO = GPIO_AD_31 (K17). They go directly to U121 and U123. They go to U29 via R504/R502 and to U34 via R557/R555. They go to U27 through U125 (NTS0102, 3.3 V to 1.8 V). They go to J134.50/48 via R2593/R2592. Pull-ups: R397 1k / R396 1.5k (PHY0_VDD33), R1282 1k / R1283 1.5k (PHY4_VDD33), R447 1.5k (PHY1 side).
- Magnetics: no discrete transformer appears for the Ethernet ports. Integrated magnetics in J28-J32: not determined from the files.
- ESD: U26/U28 (PHY1), U30/U31 (PHY2), U32/U33 (PHY3) IP4292CZ10. U25/U124 SRV05-4 are DNP (PHY0/PHY4). The 49.9 Ω MDI terminations R391-R395 and R1275-R1278 are DNP.
- "No POE function supported" (PDF p.15, p.19). J28/J32 silk shows VC1+/VC1-.

Strap tables (fitted resistor wins; DNP alternative in brackets):

| PHY | Pin | Strap net | Level | PDF meaning |
|---|---|---|---|---|
| U121 PHY0 | 24 LED0/PHYAD0 | PHY0_LED0_AD0/PMEB | 0 (R1112 to GND) | PHYAD0; "LED: 0 (Default)" |
| U121 | 25 LED1/PHYAD1 | ECAT_LINK0 | 1 (R1117 to PHY0_VDD33) | PHYAD1. Also GPIO_AD_16 via R2159 (fitted). |
| U121 | 8 RXDV | PHY0_RXDV | 1 (R1107) | "RMII mode: 1 (Default)" |
| U121 | 12 RXD3/CLK_CTL | PHY0_RXD3 | 1 (R1105) | "REF_CLK Input mode: 1 (Default)" |
| U121 | 28 RXER/FXEN | PHY0_RXER/FXEN | 0 (R1109) | "UTP mode: 0 (Default)" |
| U121 | 10 RXD1 | PHY0_RXD1 | 0 (R1103) | not stated |
| U123 PHY4 | 24 LED0/PHYAD0 | PHY4_LED0_AD0/PMEB | 1 (R1170) | PHYAD0 |
| U123 | 25 LED1/PHYAD1 | ECAT_LINK1 | 1 (R1172) | PHYAD1. Also GPIO_AD_17 via R2160 (fitted). |
| U123 | 8 RXDV / 12 RXD3 / 28 RXER / 10 RXD1 | - | 1 / 1 / 0 / 0 | RMII, REF_CLK input, UTP |
| U27 PHY1 | 22 RXD3/PHYAD0 | RXD3_PHYAD0_1 | 1 (R430) | PHYAD0 |
| U27 | 27 RXC/PHYAD1 | RXC_PHYAD1_1 | 0 (R443) | PHYAD1 |
| U27 | 26 RXCTL/PHYAD2 | RXCTL_PHYAD2_1 | 1 (R444) | PHYAD2 |
| U27 | 25 RXD0/RXDLY | RXD0_RXDLY_1 | 1 (R429) | "Pull-up for additional 2ns delay" (RXC) |
| U27 | 24 RXD1/TXDLY | RXD1_TXDLY_1 | 1 (R428) | TXC delay |
| U27 | 23 RXD2/PLLOFF | RXD2_PLLOFF_1 | 0 (R445) | "Pull-up to disable PLL @ ALDPS mode" |
| U27 | 32 CFG_EXT/LED0 | PHY1_LED0_CFG_EXT | 1 (R434) | "EXTERNAL: 1 (Default)" |
| U27 | 33/34 CFG_LDO0/1 | PHY1_LED1/2_CFGLDO0/1 | LDO1 = 1 (R436), LDO0 = 0 (R438) | "1.8V: 10 (Default)" |
| U29 PHY2 | AD0 / AD1 / AD2 | RXD3/RXC/RXCTL_*_2 | 0 (R497) / 0 (R498) / 1 (R476) | address 4 |
| U29 | RXDLY / TXDLY / PLLOFF | - | 1 (R473) / 1 (R472) / 0 (R500) | - |
| U29 | CFG_EXT / LDO1:LDO0 | - | 1 (R479) / 0:0 (R494, R493) | "3.3V: 00 (Default)" |
| U34 PHY3 | AD0 / AD1 / AD2 | RXD3/RXC/RXCTL_*_3 | 1 (R526) / 1 (R527) / 1 (R551) | address 7 |
| U34 | RXDLY / TXDLY / PLLOFF | - | 1 (R525) / 1 (R524) / 0 (R552) | - |
| U34 | CFG_EXT / LDO1:LDO0 | - | 1 (R530) / 0:0 (R545, R544) | "3.3V: 00 (Default)" |

ENET0 (PHY0, RMII default) signal map:

| PHY0 pin | PHY net | Fitted path to U6 | DNP ECAT0/MII path |
|---|---|---|---|
| 16 TXD0 | PHY0_TXD0 | R1237, R228: GPIO_EMC_B2_05 (T4) | R1268 to ECAT0_TXD0 (U98 B2) |
| 17 TXD1 | PHY0_TXD1 | R1238, R229: GPIO_EMC_B2_06 (T6) | R1269 to U99 B1 |
| 20 TXEN | PHY0_TXEN | R1239, R230: GPIO_EMC_B2_07 (T7) | R1267 to U99 B2 |
| 15 TXC (REF_CLK) | PHY0_TXC | R1240, R231: GPIO_EMC_B2_08 (U4) | R1266 to U100 B1 |
| 9 RXD0 | PHY0_RXD0 | R1233, R232: GPIO_EMC_B2_09 (U5) | R1262 to U100 B2 |
| 10 RXD1 | PHY0_RXD1 | R1234, R233: GPIO_EMC_B2_10 (U6) | R1263 to U101 B1 |
| 26 CRS_DV | PHY0_CRS_DV | R1122, R234: GPIO_EMC_B2_11 (P6) | R1271 to ENET3_MII_CRS, GPIO_EMC_B1_14 (R1231) |
| 28 RXER | PHY0_RXER/FXEN | R1235, R235: GPIO_EMC_B2_12 (R5) | R1261 to ECAT0_RXER, GPIO_EMC_B1_12 (R960) |
| 11 RXD2/INTB | PHY0_RXD2_INTB | R1236: ENET0_INT_B, GPIO_AD_24 (M13) | R1264 to U98 B1 |
| 21 PHYRSTB | PHY0_RST_B | R405: ENET0_RST_B, GPIO_AD_25 (M15) | R1274 to ECAT0_RST_B (GPIO_B2_01 via R958) |
| 12 RXD3, 13 RXC, 18/19 TXD2/3, 27 COL | - | none | R1265, R1259, R1270, R1272, R1273 (ECAT0 MII via U96-U101 B side) |

ENET4 (PHY4, RMII default) signal map:

| PHY4 pin | Fitted path to U6 | DNP ECAT1 (MII) path | DNP J134 path |
|---|---|---|---|
| 16 TXD0 | R1295, R238: GPIO_EMC_B2_13 (R6) | R1307 to U106 B2 | R2608 |
| 17 TXD1 | R1296, R240: GPIO_EMC_B2_14 (N8) | R1306 to U106 B1 | R2609 |
| 20 TXEN | R1294, R242: GPIO_EMC_B2_15 (R4) | R1305 to U103 B1 | R2610 |
| 15 TXC | R1293, R244: GPIO_EMC_B2_16 (R7) | R1304 to U103 B2 | R2611 |
| 9 RXD0 | R1290, R246: GPIO_EMC_B2_17 (U7) | R1300, R2116: GPIO_EMC_B1_30 | R2612 |
| 10 RXD1 | R1291, R248: GPIO_EMC_B2_18 (P8) | R1302, R2117: GPIO_EMC_B1_31 | R2613 |
| 26 CRS_DV | R1289, R250: GPIO_EMC_B2_19 (U8) | R1309, R2133: GPIO_EMC_B1_40 | R2614 |
| 28 RXER | R1292, R252: GPIO_EMC_B2_20 (R8) | R1299, R2121: GPIO_EMC_B1_33 | R2615 |
| 11 RXD2/INTB | R1313: ENET4_INT_B, GPIO_AD_12 (P17) via R137 | R1301, R2124: GPIO_EMC_B1_34 | - |
| 21 PHYRSTB | R1288: ENET4_RST_B, GPIO_AD_13 (N15) via R138 | R1312 to ECAT1_RST_B (GPIO_AD_28 via R1018) | - |
| 8 RXDV, 12 RXD3, 13 RXC, 18/19 TXD2/3, 27 COL | none | R1298/R2120 (B1_32), R1303/R2125 (B1_35), R1297/R2132 (B1_38), R1308/R2129 (B1_37), R1310/R2128 (B1_36), R1311/R1169 (B1_41) | - |

ENET1 (PHY1, RGMII, 1.8 V): TXD0-3 = GPIO_B1_00, 01, 07, 08 (E13, C12, D13, B14). TX_EN = GPIO_B1_02 (E12). TXC = GPIO_B1_03 (A14). RXD0-3 = GPIO_B1_04, 05, 09, 10 (B13, B12, A15, A13). RX_EN = GPIO_B1_06 (B10). RXC = GPIO_B1_11 (A12).

- ENET1_RST_B: GPIO_B1_13 (B11) via R2644, U410 (open drain), then U27 ~PHYRST (R469 4.7k to SENSOR_3V3).
- ENET1_INT_B: GPIO_B1_12 (A11) via R2643, from U416 Y. U416 A comes from U27 ~INT through R465, which is DNP.
- GPIO_B1_00..03 also drive the ECAT LEDs through fitted 0R (R881-R884). See "LEDs and buttons".
- MDIO through U125. U125 OE is pulled up by R1319.

ENET2 (PHY2, RGMII, 3.3 V):

| Signal | U6 pad (ball) | Path |
|---|---|---|
| TXD0 / TXD1 | GPIO_EMC_B1_27 / 26 (J3 / N4) | R225 / R224, U106 COM2 / COM1, A side |
| TX_EN / TXC | GPIO_EMC_B1_28 / 29 (F5 / E4) | R226 / R227, U103 COM1 / COM2, A side |
| TXD2 / TXD3 | GPIO_EMC_B1_25 / 24 (N3 / P2) | R223 / R222, direct |
| RX_EN, RXD0, RXD1, RXC, RXD2, RXD3 | GPIO_EMC_B1_13, 16, 17, 21, 22, 23 (F3, H1, E2, K4, L3, F1) | R216-R221 and R511-R516 |
| ~PHYRST (ENET2_RST_B) | GPIO_AD_28 (L16) | direct, R522 4.7k pull-up |
| ~INT (ENET2_INT_B) | GPIO_AON_19 (D5) via R1087 and GPIO_AD_32 (J17) via R128 | R518, R517 4.7k pull-up |

- U103/U106 SEL = NETC2_ECAT1_SEL from J72. ~EN = OE_NETC2_ECAT1_EN from J65. Both default 2-3 = A side = PHY2 (PDF p.17).

ENET3 (PHY3, RGMII, 3.3 V): all signals pass U96-U101 (A side = PHY3, B side = ECAT0 MII of PHY0).

| U6 pad (ball) | Switch | A: PHY3 | B: ECAT0 |
|---|---|---|---|
| GPIO_EMC_B1_00 (H3) | U96 COM1 | TXD3 | ECAT0_TXD3 (R1272 DNP) |
| GPIO_EMC_B1_01 (H4) | U96 COM2 | TXD2 | ECAT0_TXD2 (R1270 DNP) |
| GPIO_EMC_B1_02 (K2) | U97 COM1 | RXC | ECAT0_RXCLK (R1259 DNP) |
| GPIO_EMC_B1_03 (G3) | U97 COM2 | RXD3 | ECAT0_RXD3 (R1265 DNP) |
| GPIO_EMC_B1_04 (J4) | U98 COM1 | RXD2 | ECAT0_RXD2 (R1264 DNP) |
| GPIO_EMC_B1_05 (H6) | U98 COM2 | TXD0 | ECAT0_TXD0 (R1268 DNP) |
| GPIO_EMC_B1_06 (K3) | U99 COM1 | TXD1 | ECAT0_TXD1 (R1269 DNP) |
| GPIO_EMC_B1_07 (M3) | U99 COM2 | TX_EN | ECAT0_TXEN (R1267 DNP) |
| GPIO_EMC_B1_08 (H5) | U100 COM1 | TXC | ECAT0_TX_REF_CLK (R1266 DNP) |
| GPIO_EMC_B1_09 (E1) | U100 COM2 | RXD0 | ECAT0_RXD0 (R1262 DNP) |
| GPIO_EMC_B1_10 (E3) | U101 COM1 | RXD1 | ECAT0_RXD1 (R1263 DNP) |
| GPIO_EMC_B1_11 (F2) | U101 COM2 | RX_EN | ECAT0_RX_DV (R1260 DNP) |

- SEL = NETC3_ECAT0_SEL from J73. ~EN = OE_NETC3_ECAT0_EN from J63. Both default 2-3 = PHY3 (PDF p.18).
- ENET3_RST_B: GPIO_B2_01 (E10) via R114, U417 (VCC FLASH_VCC), then ENET3_RST_B_3V3 to U34 ~PHYRST.
- ENET3_INT_B: U34 ~INT via R571, U418, then GPIO_B2_00 (E9) via R111 (R2697 4.7k to FLASH_VCC).

EtherCAT use case 2 (PDF p.31, "Resistors and Switch Option List"). It gives "PHY1 RGMII, PHY0 MII, PHY2 RGMII, PHY3 RGMII, PHY4 MII":

- PHY0 to MII: DNP R959, R1229, R1230, R1122, R1235, R1233, R1234, R1240, R1239, R1237, R1238, R405, R1236. Populate R960, R1231, R1232, R1259-R1274. Switch U96-U101 to path B.
- PHY4 to MII: DNP R1289, R1292, R1290, R1291, R1293, R1294, R1295, R1296, R1288, R1313. Populate R1297-R1312, R2116, R2117, R2120, R2121, R2124, R2125, R2128, R2129, R2132, R2133, R1169. Switch U103, U106 to path B.
- The PDF p.15/p.19 also says: "1. Change RXDV (MII/RMII Mode Config) 2. Resistor rework".

ECAT LED and link signals:

| Net | Source | LED |
|---|---|---|
| ECAT_SYNC0 | GPIO_B1_03 (ENET1_RGMII_TXC) via R881 | D31 green via Q19 (silk SYNC0) |
| ECAT_SYNC1 | GPIO_B1_02 (ENET1_RGMII_TX_EN) via R882 | D32 red via Q20 (SYNC1) |
| ECAT_ACT0 | GPIO_B1_00 (ENET1_RGMII_TXD0) via R883 | D33 red via Q21 (ACT0) |
| ECAT_ACT1 | GPIO_B1_01 (ENET1_RGMII_TXD1) via R884 | D35 green via Q23 (ACT1) |
| ECAT_LINK0 | U121 LED1/PHYAD1, J28.14 | GPIO_AD_16 via R2159 |
| ECAT_LINK1 | U123 LED1/PHYAD1, J32.14 | GPIO_AD_17 via R2160 |

J134 ENET4 daughter card: "Only support 3.3V ENET IO daughter cards". "TJA1103SDB (Default)" in the daughter card list (PDF p.20). All J134 data lines reach U6 only through DNP options R2603-R2615 and R2620. ENET4_CARD_DET_B = GPIO_EMC_B2_03 (T5) via R2596 (fitted). The pinout is in the appendix.

EEPROM U48 24LC32A is on page 15, on bus I3C2_SCL/SDA (GPIO_AD_18/19). A0 = 0 (R803). WP = GND (R804). The PDF says "0xA0 = write, 0xA1 = read".

### USB (sheet 21)

| Port | Connector | U6 pins | VBUS switch | ID | Power enable | Over-current |
|---|---|---|---|---|---|---|
| USB1 OTG | J33 micro-AB | USB1_DP E17, USB1_DN E16 via L16 choke (R628/R623 0R bypass DNP). USB1_VBUS D17 = 5V_USB_OTG1. | U37 NX5P3090 (5V_SYS in) | GPIO_AD_09 (R16) via R107; Q11 gate | U37 EN = Q11 drain (ID). GPIO_AD_10 USB_OTG1_PWR link R630 is DNP. | GPIO_AD_11 (P16) via R1053 (USB_OTG1_OC) |
| USB2 OTG | J68 micro-AB | USB2_DP C17, USB2_DN C16 via L19 (R637/R634 DNP). M.2 USB via R690/R691 (DNP). | U39 | GPIO_AD_08 (T14) via R106; Q12 gate | U39 EN = Q12 drain. GPIO_AD_07 link R641 DNP. | GPIO_AD_06 (N13) via R104 |

- PDF p.21: "USB ID is a processor Analog Sense Input. Host --> ID = GND. Device --> ID = Floating".
- ESD: U38, U40 RClamp0854P.

### CAN (sheet 22)

| Bus | Transceiver | TXD | RXD | STB (S pin) | Bus connector | Termination |
|---|---|---|---|---|---|---|
| CAN1 | U41 TJA1057GT/3 | GPIO_AON_06 (E7) via R1342 | GPIO_AON_07 (C6) via R1343 | R648 100k to GND. CAN_STBY (GPIO_AD_29) link R647 is DNP. | J34 (DNP), pins 1 = CAN1_H, 3 = CAN1_L | R650/R651 62 Ω (split). FL1 choke DNP, bypassed by R649/R652. D21 NUP2105L. |
| CAN3 | U42 TJA1057GT/3 | GPIO_AON_18 (E6) via R1344 | GPIO_AON_03 (C8) direct | R657 100k to GND. R656 DNP. | J35 (DNP) | R659/R660 62 Ω. FL2 DNP. D22. |

- VCC = 5V_SYS (R644/R653). VIO = SENSOR_3V3.

### M.2 socket J36 (sheet 23)

- SDIO: through U63-U65 A side (J76 = 2-3 needed; default is the SD card).
- BT UART (LPUART10 net names BT_UART10_*): TXD = GPIO_AD_32 (R144), RTS = GPIO_AD_35 (R149), RXD = GPIO_AD_33 (R146), CTS = GPIO_AD_34 (R148). U43/U44 translate 3.3 V to 1.8 V. RXD and CTS links on the 1.8 V side (R696, R697) are DNP.
- PCM: BCLK = GPIO_AD_22, SYNC = GPIO_AD_23, TXD = GPIO_AD_21, RXD = GPIO_AD_20 (R699 DNP). J78/J79 default 1-2, J80/J81 default open (PDF p.23).
- Control: WIFI_RST_B = GPIO_AD_07 (R135). WL_DEV_WAKE = GPIO_AD_05. BT_DEV_WAKE = GPIO_AON_20. WL_RST#/W_DISABLE1 = GPIO_AD_17. BT_RST#/W_DISABLE2 = GPIO_AD_16. BT_WAKE_B_3V3 = GPIO_AD_18. WIFI_WAKE_B_3V3 = GPIO_AD_10 through J105 (default open).
- I2C: LPI2C2 (GPIO_AON_15/16) through U126 to J36.58/60.
- Supply WL_3V3. SUSCLK from Y3. LEDs D23 (WIFI_LED1_B), D24 (BT_LED2_B).

### Audio (sheets 12, 13, 14, 27)

Codec U369 WM8962:

| Codec pin | Net / path | U6 pad (ball) |
|---|---|---|
| G7 MCLK | R2140, SAI1_MCLK, R86 | GPIO_AON_24 (C1) |
| E1 BCLK | J98 (default 1-2), SAI1_TX_BCLK, R85 | GPIO_AON_23 (C2) |
| D3 LRCLK | J97 (default 1-2), SAI1_TX_SYNC, R84 | GPIO_AON_22 (C3) |
| D1 DACDAT | J100 (default 1-2), SAI1_TXD[0], R83 | GPIO_AON_21 (F6) |
| D2 ADCDAT | J99 (default 1-2), SAI1_RXD[0], R87 | GPIO_AON_25 (D2) |
| E2 SDA / F1 SCLK | LPI2C2_SDA / LPI2C2_SCL (R1026/R1027 4.7k) | GPIO_AON_15 (B3) / GPIO_AON_16 (C5) |
| E3 GPIO6 | AUD_INT via R2145, R2153 | GPIO_AON_05 (C7) (shared with LPSPI1_PCS0) |
| HP detect | HP_DET_B (J101.6) via R2152 | GPIO_AON_04 (B4) (shared) |

- Alternate BCLK/LRCLK links from SAI1_RX_BCLK/RX_SYNC (R2138/R2139) are DNP.
- Outputs: headphone J101. Speaker headers J95/J96 are DNP; SPK_* nets go through R2141-R2144. Mic P2 (electret).
- SAI1 also goes to audio main J47 (DC_I2S1_*) with fitted 0R R92-R99 (R97 DNP).

DMIC (sheet 12): DMIC_CLK = GPIO_AD_00 (N12) via R867. DMIC_DATA0 = GPIO_AD_01 (R868), DATA1 = GPIO_AD_02 (R100), DATA2 = GPIO_AD_03 (R101), DATA3 = GPIO_AD_04 (R102).

- U116 and U117 share the data line N101293462. It goes to DMIC_DATA0 through R343.
- U118 and U119 (U119 DNP) share N101293775. It goes to DMIC_DATA1 through R344.
- DMIC_DATA2 and DMIC_DATA3 go only to J67 (8-channel extension).

SPDIF (sheet 14): SPDIF_IN = GPIO_AD_15 via R113 and J25. SPDIF_OUT = GPIO_AD_16 via R116 and J26. J23 supplies SPDIF_VCC. J23, J25 and J26 default Open (PDF p.14). RCA J24/J27 and transformers T1/T2 are DNP. SPDIF_LOCK, SPDIF_SR_CLK and SPDIF_EXT_CLK (GPIO_AD_12/13/14) go only to TP16-TP18.

Audio aux J48 (DC_I2S4_* on GPIO_B2_00..06): every link (R125-R134) is DNP. PDF p.27: "If Audio aux conn (J48) is used, please mount resistors below".

### SINC, I3C and sensors (sheets 28, 30)

- U45 AMC1106M05 (SINC2): CLKIN = SINC2_EMCLK = GPIO_AD_32 (J17) via R124. DOUT = SINC2_EMBIT = GPIO_AD_33 (J16) via R126. SINC2_MOD_CLK = GPIO_AD_35 (H17) to TP41. Analog input from J49 (default OPEN) through R768/R769 10 Ω, with D28 clamps. Isolated ground SINC_AGND is tied to GND by R770.
- I3C2 bus: I3C2_SCL = GPIO_AD_18 (K16) via R120. I3C2_SDA = GPIO_AD_19 (L13) via R122. Devices: U46 LSM6DSOX, U48 EEPROM, J47 A7/A8, J50, J51 (via R784/R785).
  - Pull-ups R783/R782/R798/R801 4.7k (SENSOR_3V3) and R776/R775 75k (VCC_I3C).
  - I3C2_PUR (J50.3) has R778 1.5k to SDA. Its GPIO_AD_17 link R142 is DNP (rev C3 change "DNP R142 for ECAT_LINK").
  - U46 SA0 is not strapped (R774 and R779 both DNP). INT1 is tied to VCC_I3C (R773). INT2 goes to TP44.
- U115 FXLS8974 accelerometer: LPI2C2 via R1032/R1028. SA0 = 1 (R1038 100k pull-up). INTF_SEL = 0 (R1034). BT_MODE = 0 (R1035). INT1/INT2 links (R1029/R1030 to INT1_COMBO/INT2_COMBO = GPIO_AON_17/18) are DNP.
- LPI2C2 bus members: U369, U115, J134.52/54 (ENET ID), U126 (M.2), J44.18/20.

### ADC-related pins

- ADC_VREFH (H16): see "MCU supply banks". DAC_OUT (J12): TP9 and D20 only.
- Arduino analog positions: J45.A1 and J45.A2 connect through R766/R762 5.6k with DNP links R767/R763 to GPIO_AD_34/33. Dividers R765/R761 10k go to GND. J39.A2 uses R728 5.6k, R735 (DNP), GPIO_AD_35. With the DNP links, these header pins are not connected to the MCU.
- ADC channel names of GPIO_AD pads: not determined from the files.

### LEDs and buttons

| Ref | Colour | Drive | Net | U6 pad (ball) | Active |
|---|---|---|---|---|---|
| D6 | green | Q7, R35 2.2k, R32 220 Ω | USER_LED_CTL1 | GPIO_AD_27 (M16) | high |
| D7 | red | Q8, R36 2.2k, R33 220 Ω | USER_LED_CTL2 | GPIO_AD_26 (M14) | high |
| D31 / D32 / D33 / D35 | green / red / red / green | Q19 / Q20 / Q21 / Q23 | ECAT_SYNC0 / SYNC1 / ACT0 / ACT1 | GPIO_B1_03 / 02 / 00 / 01 | high |
| D3 | red/green | Q4 / R7 | WALL_OVP_LED / 5V_SYS | - | power and over-voltage |
| D29, D30, D39 | green, green, red | U55 | MCU-Link | - | - |
| D37 | red/green | U72 CBUS0/1 | TXLED/RXLED | - | FT232 activity |
| D23, D24 | red | J36 | WIFI_LED1_B, BT_LED2_B | - | M.2 module |

| Button | Silk (PDF p.4) | Net | Target |
|---|---|---|---|
| SW2 | ONOFF | ONOFF | U6 ONOFF (U10) |
| SW3 | POWER RESET | POR_CTL | POR_B through U361A, J90 |
| SW4 | WAKEUP | WAKEUP | U6 WAKEUP (T8) |
| SW7 | POR_B RST | RST_TGTMCU_B | POR_B through U361B and J88 (open by default) |
| SW8 | GPIO INT BUTTON | GPIO_BUTTON | GPIO_AON_04 (B4) via R2155. Pull-up R2154 is DNP. Shared with LPSPI1_SCK and HP_DET_B. |
| SW6 | (MCU-Link) | - | U55 RESETN |
| SW1 | power slide | - | Q2 gate |

### Expansion headers (summary)

| Ref | Type | Function (PDF) | Main signals |
|---|---|---|---|
| J39 | 2x8 socket | Arduino | B1/B2 = LPUART1 RX/TX (GPIO_AON_09/08); B3-B8 = GPIO_AD_15, 06, 12, 13, 07, 08 |
| J41 | 2x6 socket | Arduino | GPIO_AD_02, 03, 04, 05, 19, 18 |
| J44 | 2x10 socket | Arduino | GPIO_AD_10, 09, SD_B1_00..03, LPI2C2 (AON_15/16); options GPIO_AD_21/07/22 via 100 Ω + DNP |
| J45 | 2x8 socket | Arduino | GPIO_AD_00..05, 5V_SYS, SENSOR_3V3, J46 (RST_TGTMCU_B) |
| J69 | 2x10 header | FlexIO header | GPIO_AD_00..17 (fitted 0R R1053-R1073) |
| J70, J62 | 1x8 socket | mikroBUS-style (Mikroe Click, PDF p.30) | J70: GPIO_AD_06, 15, AON_09, AON_08, AD_18, AD_19, 5V, GND. J62: GPIO_AD_08, RST, SD_B1_00, 01, 03, 02, 3V3, GND |
| J51 | 2x4 socket | I2C extension | I3C2 SCL/SDA, SENSOR_3V3 |
| J47 | 2x12 2 mm | Audio main | SAI1 (DC_I2S1_*), I3C2, DC_INT/RESET/GPIO1/2 |
| J48 | 2x5 2 mm | Audio aux | DC_I2S4_* (all DNP links) |
| J67 | 2x6 | 8-channel DMIC | DMIC_CLK, DMIC_DATA0..3 |
| J134 | 2x30 0.5 mm | ENET4 daughter card | RGMII/MII/RMII, MDIO, I2C ENET ID |
| J71 | 2x14 0.8 mm | Flash daughter card | FlexSPI1 port B 8-bit |
| J8 | 1x12 (DNP) | BBSM GPIO | GPIO_BBSM_00..09 |

The full pinouts are in the appendix "Connector pinouts".

## Jumper defaults (PDF text, matched to the nearest refdes)

| Jumper | Function (netlist) | Default |
|---|---|---|
| J1 | 5V_SYS source select | 1-2 (DC jack) |
| J3 | DCDC_3V3 to SENSOR_3V3 | 1-2 |
| J4 | U4 out to VDD_1V8 | 1-2 |
| J5 | NVCC_SD divider option | Open |
| J135 | SD1_VSELECT to Q5 | 1-2 |
| J6 | VDD_BBSM_IN | 1-2 |
| J9 | VDD_AON_IN | 1-2 |
| J10 | ADC_VREFH to VDD_1V8 | Open (internal VREF) |
| J11 | ADC_1V8_IN source | 2-3 (VDD_AON_ANA) |
| J12 | MCU_DCDC_IN | 1-2 |
| J14 | VDD_SOC_IN | 1-2 |
| J77 | DCDC_1P8 out | 1-2 |
| J57 / J76 | SD switches EN / SEL | 2-3 / 1-2 |
| J58 / J59 / J75 | FlexSPI1 B EN / A EN / A SEL | 2-3 / 2-3 / 2-3 |
| J65 / J72 | PHY2 switches EN / SEL | 2-3 / 2-3 |
| J63 / J73 | PHY3 switches EN / SEL | 2-3 / 2-3 |
| J97-J100 | SAI1 to codec | 1-2 |
| J23 / J25 / J26 | SPDIF supply / in / out | Open |
| J78 / J79 | M.2 PCM BCLK/SYNC 1.8 V | 1-2 |
| J80 / J81 / J105 | M.2 PCM 3.3 V / WIFI_WAKE | Open |
| J88 / J89 / J90 / J91 / J92 | POR_B sources: button / watchdog / power-on / MCU-Link / U356 | Open / Open / 1-2 / 1-2 / Open |
| J93 / J94 | OCT_FLASH_RST_B from POR / FLASH_RST | 1-2 / Open |
| J102-J104 | ISP control of BOOT_MODE | Open |
| JP2 / JP4 / JP5 / JP6 / JP7 | MCU-Link options | Open / Open / Open / 1-2 / Open |
| J49 | SINC input | Open |

## DNP and option parts

- 357 DNP parts: 285 R, 37 C, 11 TP, 8 J, 6 H, 3 U, 2 T, 2 FL, 1 JP, 1 L, 1 BH.
- DNP non-passives: U25, U124 (Ethernet TVS), U119 (DMIC), J7 (coin cell), J8 (BBSM header), J24/J27 (SPDIF RCA), J34/J35 (CAN headers), J95/J96 (speaker), JP1, T1/T2, FL1/FL2, L6, H1-H6, BH12.
- The per-pin option resistors are in the U6 pin table. The full list by sheet is in the appendix.

## Notes and anomalies

| # | Finding | Evidence |
|---|---|---|
| A1 | Octal flash U11 is fitted, but you cannot use it as is. Its CS (R296), CLK (R297) and DQS (R298) links are DNP. Its D4-D7 stay wired to GPIO_B2_03..06 through fitted R117-R123. | Sheet 09; U11 C2, B2, C3 |
| A2 | SDRAM U14/U16 are fitted (no DNP flag), but most SEMC links are DNP. SEMC A3/A5/A6/A9/A11/A12 and D16/D17 stay connected. | Sheet 11/07; R151-R204 DNP, R959/R1229/R1230/R166/R167 fitted |
| A3 | CAN bus connectors J34 and J35 are DNP in the BOM. CAN_STBY (GPIO_AD_29) is not connected (R647/R656 DNP), so the transceivers are always in normal mode. | Sheet 22 |
| A4 | GPIO_AON_06/07 carry LPSPI1 (U13) and CAN1 (U41) at the same time, through fitted R319/R315 and R1342/R1343. U41 RXD drives the LPSPI1_SDI net. | Sheet 10/22 |
| A5 | Many pads have several fitted 0R loads. GPIO_AON_04 = LPSPI1_SCK + HP_DET_B + GPIO_BUTTON. GPIO_AON_05 = LPSPI1_PCS0 + AUD_INT. GPIO_AD_15 = SPDIF_IN + SD1_CD_B + FLASH_RST + J39/J69/J70. GPIO_AON_08/09 (LPUART1) also go to J39 and J70. | U6 pin table |
| A6 | ENET2_INT_B goes to two pads with fitted links: GPIO_AON_19 (R1087) and GPIO_AD_32 (R128). GPIO_AON_19 is also LPUART12_TXD and DC_RESET. GPIO_AD_32 is also SINC2_EMCLK and BT_UART10_TXD. | U6 GPIO_AON_19, GPIO_AD_32 |
| A7 | LPUART12_RXD (GPIO_AON_20) has two possible drivers: U73 1Y (FT232 path, enabled by USB_SUSPEND_B) and U61 A3 (MCU-Link FC1 path). U61 DIR1/DIR3 = GND, so with the 74AVC4TD245 rule (DIR high = A to B) U61 drives A1 and A3. Do not use both USB serial paths at the same time. | Sheet 25/29; U61 pins 2/10, R1077, U73 |
| A8 | ENET1 PHY interrupt is not connected by default. R465 (U27 ~INT to U416) is DNP. | Sheet 16 |
| A9 | GPIO_B1_00..03 (ENET1 RGMII TXD0, TXD1, TX_EN, TXC) also drive the LED transistors Q19-Q23 through fitted R881-R884. RGMII traffic toggles D31-D35. | Sheet 16/30 |
| A10 | HyperRAM capacity: the BOM description of U15 says "64MB". The PDF block label says "HyperRAM (64Mb)". The exact capacity is not determined from the files. | design.json U15; PDF p.2/p.11 |
| A11 | PHY strap pins are wired to MCU pads. PHYAD1 of PHY0/PHY4 (ECAT_LINK0/1) connects to GPIO_AD_16/17 through fitted R2159/R2160. If firmware drives these pads during PHY reset, the PHY address can change. | Sheet 15/19 |
| A12 | SW7 (silk "POR_B RST") does not reset the MCU in the default jumper setting, because J88 is open. SW3 ("POWER RESET") resets it through J90. | Sheet 24, PDF p.24 |
| A13 | The PDF prints "off,off.off,on" under SW5. As positions 1..4, this is BOOT_MODE 001 (serial downloader), not FlexSPI NOR. Check the physical switch before you flash. | PDF p.24 |
| A14 | The W25Q128JW ~WP/IO2 and ~HOLD/IO3 pull-ups are DNP (U12: R291/R292; U10: R264/R266). In 1-bit SPI mode these pins float unless firmware drives them. | Sheet 09 |
| A15 | ENET use case 2 (ECAT1 MII on GPIO_EMC_B1_30..41) uses the same pads as HyperRAM U15 (R2114-R2131). You cannot use ECAT1 MII and HyperRAM together without rework. | Sheet 07/11; PDF p.31 |
| A16 | Two nets have only one pin: J47 pins 19 and 20 (N103889851, N103889850). They come from the source design. | `reports/verify_report.md` ERC waivers |

## Appendix

### Connector pinouts

Generated from the netlist. The "MCU pad / connection" column follows 0R links and series resistors up to three steps. `(DNP)` marks a link that is not fitted.

#### J37: BH25420B301 (CON 2X10 PLUG SHRD TH 100MIL CTR 366H AU 118L; sheet 26_Interface_JTAG)

| Pin | Pin name | Net | MCU pad / connection |
|---|---|---|---|
| 1 | 1 | JTAG_VREF | R718(100)→SENSOR_3V3 |
| 2 | 2 | SENSOR_3V3 | power rail |
| 3 | 3 | JTAG_NTRST | GPIO_AON_10 |
| 4 | 4 | GND |  |
| 5 | 5 | JTAG_TDI | GPIO_AON_12 |
| 6 | 6 | GND |  |
| 7 | 7 | JTAG_TMS | GPIO_AON_14 |
| 8 | 8 | GND |  |
| 9 | 9 | JTAG_TCK | GPIO_AON_13 |
| 10 | 10 | GND |  |
| 11 | 11 | JTAG_RTCK | R720(10K,DNP)→GND |
| 12 | 12 | GND |  |
| 13 | 13 | JTAG_TDO | GPIO_AON_11 |
| 14 | 14 | GND |  |
| 15 | 15 | JTAG_NSRST | D26.C, R714(10K,DNP) |
| 16 | 16 | GND |  |
| 17 | 17 | JTAG_DE | R713(10K,DNP)→SENSOR_3V3 |
| 18 | 18 | GND |  |
| 19 | 19 | JTAG_DACK | R721(10K)→GND |
| 20 | 20 | GND |  |

#### J56: HDR 2X5 (HDR 2X5 TH 50MIL CTR 222H AU 90L; sheet 25_MCU_Link)

| Pin | Pin name | Net | MCU pad / connection |
|---|---|---|---|
| 1 | A1 | V_TGTMCU | power rail |
| 2 | B1 | IF_SWDIO | R833(10), U60.1Y1 |
| 3 | A2 | GND |  |
| 4 | B2 | IF_SWCLK | R831(10), U60.2Y1 |
| 5 | A3 | GND |  |
| 6 | B3 | IF_TDO_SWO | R834(10), U60.4Y1 |
| 7 | A4 | IF_ISPEN | R841(10)→DBGIF_ISP0_CTRL |
| 8 | B4 | IF_TDI | R832(10) |
| 9 | A5 | IF_DETECT | R840(2.0K)→DBGIF_DETECT |
| 10 | B5 | IF_RST | R835(10), U60.3Y1 |

#### J39: CON 2x8 (CON 2X8 SKT SHRD TH 100MIL CTR 345H AU 126L; sheet 26_Interface_JTAG)

| Pin | Pin name | Net | MCU pad / connection |
|---|---|---|---|
| 1 | A1 | NC |  |
| 2 | B1 | N102038514 | GPIO_AON_09 via R722 |
| 3 | A2 | N102039011 | GPIO_AD_35 via R728(5.6K)+R735(DNP) |
| 4 | B2 | N102038516 | GPIO_AON_08 via R723 |
| 5 | A3 | NC |  |
| 6 | B3 | N102038478 | GPIO_AD_15 via R725 |
| 7 | A4 | NC |  |
| 8 | B4 | N102038763 | GPIO_AD_06 via R727; GPIO_AD_21 via R727+R747(DNP)+R1049(DNP) |
| 9 | A5 | NC |  |
| 10 | B5 | N102038480 | GPIO_AD_12 via R730 |
| 11 | A6 | NC |  |
| 12 | B6 | N102038482 | GPIO_AD_13 via R732 |
| 13 | A7 | NC |  |
| 14 | B7 | N102038508 | GPIO_AD_07 via R734 |
| 15 | A8 | NC |  |
| 16 | B8 | N102038510 | GPIO_AD_08 via R737 |

#### J41: CON 2x6 (CON 2X6 SKT SHRD TH 100MIL CTR 345H AU 126L; sheet 26_Interface_JTAG)

| Pin | Pin name | Net | MCU pad / connection |
|---|---|---|---|
| 1 | A1 | GND |  |
| 2 | B1 | N102052753 | GPIO_AD_02 via R736 |
| 3 | A2 | GND |  |
| 4 | B2 | N102052757 | GPIO_AD_03 via R733 |
| 5 | A3 | NC |  |
| 6 | B3 | N102052761 | GPIO_AD_04 via R731 |
| 7 | A4 | NC |  |
| 8 | B4 | N102052765 | GPIO_AD_05 via R729 |
| 9 | A5 | NC |  |
| 10 | B5 | N102052856 | GPIO_AD_19 via R726 |
| 11 | A6 | NC |  |
| 12 | B6 | N102052693 | GPIO_AD_18 via R724 |

#### J44: CON 2x10 (CON 2X10 SKT SHRD TH 100MIL CTR 345H AU 126L; sheet 26_Interface_JTAG)

| Pin | Pin name | Net | MCU pad / connection |
|---|---|---|---|
| 1 | 1 | N102051558 | GPIO_AD_21 via R746(100)+R1049(DNP); GPIO_AD_06 via R746(100)+R747(DNP) |
| 2 | 2 | N102040284 | GPIO_AD_10 via R750 |
| 3 | 3 | N102051560 | GPIO_AD_07 via R748(100)+R749(DNP) |
| 4 | 4 | N102040286 | GPIO_AD_09 via R752 |
| 5 | 5 | N102051556 | GPIO_AD_22 via R753(100)+R1051(DNP) |
| 6 | 6 | N102040312 | GPIO_SD_B1_00 via R751 |
| 7 | 7 | N102051598 | GPIO_AD_09 via R760(DNP) |
| 8 | 8 | N102040308 | GPIO_SD_B1_02 via R755 |
| 9 | 9 | N102051600 | GPIO_AD_30 via R764(DNP) |
| 10 | 10 | N102040306 | GPIO_SD_B1_03 via R756 |
| 11 | 11 | GND |  |
| 12 | 12 | N102040310 | GPIO_SD_B1_01 via R757 |
| 13 | 13 | GND |  |
| 14 | 14 | GND |  |
| 15 | 15 | GND |  |
| 16 | 16 | SENSOR_3V3 | power rail |
| 17 | 17 | GND |  |
| 18 | 18 | N102040383 | GPIO_AON_15 via R758 |
| 19 | 19 | GND |  |
| 20 | 20 | N102040397 | GPIO_AON_16 via R759 |

#### J45: CON 2x8 (CON 2X8 SKT SHRD TH 100MIL CTR 345H AU 126L; sheet 26_Interface_JTAG)

| Pin | Pin name | Net | MCU pad / connection |
|---|---|---|---|
| 1 | A1 | N102054920 | GPIO_AD_34 via R766(5.6K)+R767(DNP) |
| 2 | B1 | NC |  |
| 3 | A2 | N102054918 | GPIO_AD_33 via R762(5.6K)+R763(DNP) |
| 4 | B2 | SENSOR_3V3 | power rail |
| 5 | A3 | N102055791 | GPIO_AD_04 via R874 |
| 6 | B3 | N102056760 | J46.2 |
| 7 | A4 | N102055814 | GPIO_AD_05 via R873 |
| 8 | B4 | SENSOR_3V3 | power rail |
| 9 | A5 | N102055853 | GPIO_AD_03 via R872 |
| 10 | B5 | N102056178 | D27.C,  |
| 11 | A6 | N102055876 | GPIO_AD_02 via R871 |
| 12 | B6 | GND |  |
| 13 | A7 | N102055899 | GPIO_AD_01 via R870 |
| 14 | B7 | GND |  |
| 15 | A8 | N102054567 | GPIO_AD_00 via R869 |
| 16 | B8 | 5V_SYS | power rail |

#### J69: HDR 2X10 (HDR 2X10 TH 100MIL CTR 344H AU 118L; sheet 26_Interface_JTAG)

| Pin | Pin name | Net | MCU pad / connection |
|---|---|---|---|
| 1 | 1 | SENSOR_3V3 | power rail |
| 2 | 2 | GND |  |
| 3 | 3 | N105216901 | GPIO_AD_00 via R1067 |
| 4 | 4 | N105217449 | GPIO_AD_01 via R1056 |
| 5 | 5 | N105216903 | GPIO_AD_02 via R1064 |
| 6 | 6 | N105217451 | GPIO_AD_03 via R1054 |
| 7 | 7 | N105216905 | GPIO_AD_04 via R1069 |
| 8 | 8 | N105217453 | GPIO_AD_05 via R1059 |
| 9 | 9 | N105216907 | GPIO_AD_06 via R1066; GPIO_AD_21 via R1066+R747(DNP)+R1049(DNP) |
| 10 | 10 | N105217455 | GPIO_AD_07 via R1057 |
| 11 | 11 | N105216909 | GPIO_AD_08 via R1068 |
| 12 | 12 | N105217467 | GPIO_AD_09 via R1058 |
| 13 | 13 | N105216911 | GPIO_AD_10 via R1065 |
| 14 | 14 | N105217469 | GPIO_AD_11 via R1055 |
| 15 | 15 | N105216913 | GPIO_AD_12 via R1073 |
| 16 | 16 | N105217471 | GPIO_AD_13 via R1063 |
| 17 | 17 | N105216915 | GPIO_AD_14 via R1071 |
| 18 | 18 | N105217473 | GPIO_AD_15 via R1061 |
| 19 | 19 | N105216917 | GPIO_AD_16 via R1072 |
| 20 | 20 | N105217475 | GPIO_AD_17 via R1062 |

#### J70: SKT_1X8 (CON 1X8 SKT TH 100MIL SP 344H AU 118L; sheet 30_MISC)

| Pin | Pin name | Net | MCU pad / connection |
|---|---|---|---|
| 1 | 1 | GPIO_AD_06 | GPIO_AD_06; GPIO_AD_21 via R747(DNP)+R1049(DNP) |
| 2 | 2 | GPIO_AD_15 | GPIO_AD_15 |
| 3 | 3 | GPIO_AON_09 | GPIO_AON_09 |
| 4 | 4 | GPIO_AON_08 | GPIO_AON_08 |
| 5 | 5 | GPIO_AD_18 | GPIO_AD_18 |
| 6 | 6 | GPIO_AD_19 | GPIO_AD_19; GPIO_AD_17 via R122+R778(1.5K)+R142(DNP) |
| 7 | 7 | 5V_SYS | power rail |
| 8 | 8 | GND |  |

#### J62: SKT_1X8 (CON 1X8 SKT TH 100MIL SP 344H AU 118L; sheet 30_MISC)

| Pin | Pin name | Net | MCU pad / connection |
|---|---|---|---|
| 1 | 1 | GPIO_AD_08 | GPIO_AD_08 |
| 2 | 2 | RST_TGTMCU_B | J46.1, R1041(100K,DNP)→SENSOR_3V3, R2099(100K)→V_TGTMCU, SW7.2, SW7.4, U361.I |
| 3 | 3 | GPIO_SD_B1_00 | GPIO_SD_B1_00 |
| 4 | 4 | GPIO_SD_B1_01 | GPIO_SD_B1_01 |
| 5 | 5 | GPIO_SD_B1_03 | GPIO_SD_B1_03 |
| 6 | 6 | GPIO_SD_B1_02 | GPIO_SD_B1_02 |
| 7 | 7 | SENSOR_3V3 | power rail |
| 8 | 8 | GND |  |

#### J51: SSM-104-L-DV (CON 2X4 SKT SMT 2.54MM CTR 300H AU; sheet 30_MISC)

| Pin | Pin name | Net | MCU pad / connection |
|---|---|---|---|
| 1 | A1 | SENSOR_3V3 | power rail |
| 2 | B1 | SENSOR_3V3 | power rail |
| 3 | A2 | N103834887 | GPIO_AD_18 via R784+R120 |
| 4 | B2 | N103834887 | GPIO_AD_18 via R784+R120 |
| 5 | A3 | N103834897 | GPIO_AD_19 via R785+R122; GPIO_AD_17 via R785+R778(1.5K)+R142(DNP) |
| 6 | B3 | N103834897 | GPIO_AD_19 via R785+R122; GPIO_AD_17 via R785+R778(1.5K)+R142(DNP) |
| 7 | A4 | GND |  |
| 8 | B4 | GND |  |

#### J47: HDR_2x12 (HDR 2X12 TH 2MM CTR 246H AU 110L; sheet 27_Audio_Extension)

| Pin | Pin name | Net | MCU pad / connection |
|---|---|---|---|
| 1 | A1 | DC_I2S1_MCLK | GPIO_AON_24 via R95 |
| 2 | B1 | GND |  |
| 3 | A2 | DC_INT | GPIO_AON_18 via R1085 |
| 4 | B2 | SENSOR_3V3 | power rail |
| 5 | A3 | DC_I2S1_RX_BCLK | GPIO_AON_26 via R98 |
| 6 | B3 | GND |  |
| 7 | A4 | DC_RESET | GPIO_AON_19 via R1084; GPIO_AD_32 via R1084+R1087+R128 |
| 8 | B4 | VDD_1V8 | power rail |
| 9 | A5 | DC_I2S1_RX_SYNC | GPIO_AON_27 via R99 |
| 10 | B5 | 5V_SYS | power rail |
| 11 | A6 | DC_I2S1_RX_D0 | GPIO_AON_25 via R96 |
| 12 | B6 | 5V_SYS | power rail |
| 13 | A7 | I3C2_SCL | GPIO_AD_18 via R120 |
| 14 | B7 | GND |  |
| 15 | A8 | I3C2_SDA | GPIO_AD_19 via R122; GPIO_AD_17 via R778(1.5K)+R142(DNP) |
| 16 | B8 | DC_I2S1_TX_SYNC | GPIO_AON_22 via R93 |
| 17 | A9 | DC_I2S1_TX_D0 | GPIO_AON_21 via R92 |
| 18 | B9 | DC_I2S1_TX_D1 | GPIO_AON_25 via R97(DNP) |
| 19 | A10 | N103889851 |  |
| 20 | B10 | N103889850 |  |
| 21 | A11 | DC_GPIO1 | GPIO_AON_20 via R1083 |
| 22 | B11 | DC_GPIO2 | GPIO_AON_17 via R1086 |
| 23 | A12 | DC_I2S1_TX_BCLK | GPIO_AON_23 via R94 |
| 24 | B12 | GND |  |

#### J48: HDR_2x5 (HDR 2X5 TH 2MM CTR 246H AU 110L; sheet 27_Audio_Extension)

| Pin | Pin name | Net | MCU pad / connection |
|---|---|---|---|
| 1 | A1 | DC_I2S4_MCLK | GPIO_B2_00 via R125(DNP) |
| 2 | B1 | GND |  |
| 3 | A2 | DC_I2S4_TX_BCLK | GPIO_B2_01 via R127(DNP) |
| 4 | B2 | GND |  |
| 5 | A3 | DC_I2S4_RX_BCLK | GPIO_B2_05 via R133(DNP) |
| 6 | B3 | GND |  |
| 7 | A4 | DC_I2S4_RX_SYNC | GPIO_B2_04 via R132(DNP) |
| 8 | B4 | DC_I2S4_RX_D0 | GPIO_B2_06 via R134(DNP) |
| 9 | A5 | DC_I2S4_TX_SYNC | GPIO_B2_02 via R129(DNP) |
| 10 | B5 | DC_I2S4_TX_D0 | GPIO_B2_03 via R131(DNP) |

#### J67: HDR 2X6 (HDR 2X6 TH 100MIL CTR 344H AU 118L; sheet 12_DMIC)

| Pin | Pin name | Net | MCU pad / connection |
|---|---|---|---|
| 1 | A1 | SENSOR_3V3 | power rail |
| 2 | B1 | SENSOR_3V3 | power rail |
| 3 | A2 | N105054073 | GPIO_AD_00 via R1021+R867 |
| 4 | B2 | N105054132 | GPIO_AD_01 via R1022+R868 |
| 5 | A3 | N105054073 | GPIO_AD_00 via R1021+R867 |
| 6 | B3 | N105054134 | GPIO_AD_02 via R1023+R100 |
| 7 | A4 | N105054073 | GPIO_AD_00 via R1021+R867 |
| 8 | B4 | N105054136 | GPIO_AD_03 via R1024+R101 |
| 9 | A5 | N105054073 | GPIO_AD_00 via R1021+R867 |
| 10 | B5 | N105054138 | GPIO_AD_04 via R1025+R102 |
| 11 | A6 | GND |  |
| 12 | B6 | GND |  |

#### J134: QSH-030-01-L-D-A-K-TR (CON 2X30 SKT SMT 0.5MM SP 120H AU  MOUNTING HOLES TO MATE CABLE HQCD-030-15.00-TBL-TBR-1-SDB; sheet 20_RGMII_MII_RMII_DC)

| Pin | Pin name | Net | MCU pad / connection |
|---|---|---|---|
| 1 | 1 | SENSOR_3V3 | power rail |
| 2 | 2 | GND |  |
| 3 | 3 | SENSOR_3V3 | power rail |
| 4 | 4 | ENET_REF_CLK | TP1055 |
| 5 | 5 | ENET4_CARD_DET_B | GPIO_EMC_B2_03 via R2596 |
| 6 | 6 | GND |  |
| 7 | 7 | NC |  |
| 8 | 8 | CONN_ENET_TD3 | GPIO_EMC_B2_11 via R2616+R2606(DNP)+R234 |
| 9 | 9 | NC |  |
| 10 | 10 | CONN_ENET_TD2 | GPIO_EMC_B2_12 via R2617+R2607(DNP)+R235 |
| 11 | 11 | GND |  |
| 12 | 12 | GND |  |
| 13 | 13 | NC |  |
| 14 | 14 | CONN_ENET_TD1 | GPIO_EMC_B2_14 via R2576+R2609(DNP)+R240 |
| 15 | 15 | NC |  |
| 16 | 16 | CONN_ENET_TD0 | GPIO_EMC_B2_13 via R271+R2608(DNP)+R238 |
| 17 | 17 | GND |  |
| 18 | 18 | GND |  |
| 19 | 19 | N107755006 | TP1056 |
| 20 | 20 | CONN_ENET_TXC | GPIO_EMC_B2_16 via R272+R2611(DNP)+R244 |
| 21 | 21 | GND |  |
| 22 | 22 | GND |  |
| 23 | 23 | NC |  |
| 24 | 24 | CONN_ENET_TX_CTL | GPIO_EMC_B2_15 via R273+R2610(DNP)+R242 |
| 25 | 25 | GND |  |
| 26 | 26 | GND |  |
| 27 | 27 | N107755030 | TP1057 |
| 28 | 28 | CONN_ENET_RX_CTL | GPIO_EMC_B2_19 via R274+R2614(DNP)+R250 |
| 29 | 29 | GND |  |
| 30 | 30 | GND |  |
| 31 | 31 | NC |  |
| 32 | 32 | CONN_ENET_RXC | GPIO_EMC_B2_08 via R275+R2603(DNP)+R231 |
| 33 | 33 | GND |  |
| 34 | 34 | GND |  |
| 35 | 35 | NC |  |
| 36 | 36 | CONN_ENET_RD0 | GPIO_EMC_B2_17 via R276+R2612(DNP)+R246 |
| 37 | 37 | NC |  |
| 38 | 38 | CONN_ENET_RD1 | GPIO_EMC_B2_18 via R277+R2613(DNP)+R248 |
| 39 | 39 | GND |  |
| 40 | 40 | GND |  |
| 41 | 41 | N107755069 | TP1058 |
| 42 | 42 | CONN_ENET_RD2 | GPIO_EMC_B2_10 via R2618+R2605(DNP)+R233 |
| 43 | 43 | ENET_INH_B | R280(0)→N107755071[R283(0,DNP)→ENET_INH, TP1059] |
| 44 | 44 | CONN_ENET_RD3 | GPIO_EMC_B2_09 via R2619+R2604(DNP)+R232 |
| 45 | 45 | GND |  |
| 46 | 46 | GND |  |
| 47 | 47 | ENET4_RXER_DC | GPIO_EMC_B2_20 via R2615(DNP)+R252 |
| 48 | 48 | CONN_ENET_MDIO | GPIO_AD_31 via R2592 |
| 49 | 49 | ENET_INH | R283(0,DNP)→N107755071[R280(0)→ENET_INH_B, TP1059] |
| 50 | 50 | CONN_ENET_MDC | GPIO_AD_30 via R2593+R1052 |
| 51 | 51 | WAKE_IN_OUT | GPIO_EMC_B2_04 via R284(DNP)+R2597 |
| 52 | 52 | I2C_SDA_ENET_ID | GPIO_AON_15 via R285+R79 |
| 53 | 53 | GND |  |
| 54 | 54 | I2C_SCL_ENET_ID | GPIO_AON_16 via R2579+R80 |
| 55 | 55 | ENET4_TXER | GPIO_EMC_B2_07 via R2620(DNP)+R230 |
| 56 | 56 | N107755107 | GPIO_AD_12 via R2586+R137 |
| 57 | 57 | P_ENET4_VDDIO | power rail |
| 58 | 58 | N107755114 | TP1064 |
| 59 | 59 | N107755120 | R2584(0)→5V_SYS |
| 60 | 60 | N107755122 | GPIO_AD_13 via R2587+R138 |
| SH1 | SH1 | GND |  |
| SH2 | SH2 | GND |  |
| SH3 | SH3 | GND |  |
| SH4 | SH4 | GND |  |

#### J36: M.2 MINI CARD (CON 67 M.2 NGFF MINI CARD DOUBLE SIDE RA SMT 0.5MM SP 165H AU; sheet 23_M2_Socket)

| Pin | Pin name | Net | MCU pad / connection |
|---|---|---|---|
| 1 | GND1 | GND |  |
| 2 | 3V3_1 | WL_3V3 | power rail |
| 3 | USB_D+ | N101733829 | L21.1 |
| 4 | 3V3_2 | WL_3V3 | power rail |
| 5 | USB_D- | N101733827 | L21.4 |
| 6 | ~{LED1} | WIFI_LED1_B | D23.CATHODE,  |
| 7 | GND2 | GND |  |
| 8 | I2S_SCK | N101734644 | R683(0)→BT_PCM_BCLK_1V8[J78.2, R701(0)→N101754296] |
| 9 | SDIO_CLK | N101734331 | R668(0)→WIFI_SDIO_CLK[U63.A2] |
| 10 | I2S_WS | N101734640 | R684(0)→BT_PCM_SYNC_1V8[J79.2, R703(0)→N101754314] |
| 11 | SDIO_CMD | N101734351 | R670(0)→WIFI_SDIO_CMD[U63.A1] |
| 12 | I2S_SD_IN | N101734642 | R685(0)→BT_PCM_RXD_1V8[U44.A4] |
| 13 | SDIO_DATA0 | N101734355 | R671(0)→WIFI_SDIO_D0[U64.A1] |
| 14 | I2S_SD_OUT | N101734654 | R687(0)→BT_PCM_TXD_1V8[U43.B4] |
| 15 | SDIO_DATA1 | N101734367 | R672(0)→WIFI_SDIO_D1[U64.A2] |
| 16 | ~{LED2} | BT_LED2_B | D24.CATHODE,  |
| 17 | SDIO_DATA2 | N101734379 | R673(0)→WIFI_SDIO_D2[U65.A1] |
| 18 | GND3 | GND |  |
| 19 | SDIO_DATA3 | N101734391 | R674(0)→WIFI_SDIO_D3[U65.A2] |
| 20 | ~{UART_WAKE} | N101734503 | GPIO_AD_18 via R677+R143 |
| 21 | ~{SDIO_WAKE} | N101734410 | R675(0)→WIFI_WAKE_B_1V8[U44.A1] |
| 22 | UART_RXD | N101734471 | R678(0)→BT_UART_RXD_1V8[U44.A2] |
| 23 | ~{SDIO_RST} | N101734224 | R676(0)→WIFI_RST_B_1V8[U43.B1] |
| 32 | UART_TXD | N101734459 | R680(0)→BT_UART_TXD_1V8[U43.B2] |
| 33 | GND5 | GND |  |
| 34 | UART_CTS | N101734453 | R681(0)→BT_UART_CTS_1V8[U44.A3] |
| 35 | PET_P0 | NC |  |
| 36 | UART_RTS | N101734451 | R682(0)→BT_UART_RTS_1V8[U43.B3] |
| 37 | PET_N0 | NC |  |
| 38 | VEN_DEF1 | SPI_TXD_1V8 | GPIO_B2_01 via R2635(100)+R2642(DNP) |
| 39 | GND4 | GND |  |
| 40 | VEN_DEF2 | SPI_RXD_1V8 | GPIO_B2_00 via R2166(100)+R2641(DNP) |
| 41 | PER_P0 | NC |  |
| 42 | VEN_DEF3 | BT_DEV_WAKE_1V8 | GPIO_B1_13 via R2168(100)+R2640(DNP) |
| 43 | PER_N0 | NC |  |
| 44 | COEX3 | COEX3 | J108.5,  |
| 45 | GND6 | GND |  |
| 46 | COEX2 | COEX2 | J108.4,  |
| 47 | REFCLK_P0 | NC |  |
| 48 | COEX1 | COEX1 | J108.3,  |
| 49 | REFCLK_N0 | NC |  |
| 50 | SUSCLK | N101733765 | R686(0)→N105488843[Y3.CLKOUT] |
| 51 | GND7 | GND |  |
| 52 | ~{PERST0} | NC |  |
| 53 | ~{CLKREQ0} | NC |  |
| 54 | ~{W_DISABLE2} | N101734218 | GPIO_AD_16 via R679(27)+R669+R141 |
| 55 | ~{PEWAKE0} | NC |  |
| 56 | ~{W_DISABLE1} | N101734037 | GPIO_AD_17 via R663(27)+R664+R118 |
| 57 | GND8 | GND |  |
| 58 | I2C_DATA | N101733917 | R688(0)→I2C2_SDA_1V8[R692(4.7K)→VDD_1V8, U126.A1] |
| 59 | PET_P1 | NC |  |
| 60 | I2C_CLK | N101733919 | R689(0)→I2C2_SCL_1V8[R694(4.7K)→VDD_1V8, U126.A2] |
| 61 | PET_N1 | NC |  |
| 62 | ~{ALERT} | NC |  |
| 63 | GND9 | GND |  |
| 64 | RESERVED | SPI_FRM_1V8 | GPIO_B1_12 via R2169(100)+R2639(DNP) |
| 65 | PER_P1 | NC |  |
| 66 | ~{PERST1} | NC |  |
| 67 | PER_N1 | NC |  |
| 68 | ~{CLKREQ1} | NC |  |
| 69 | GND10 | GND |  |
| 70 | ~{PEWAKE1} | NC |  |
| 71 | REFCLK_P1 | NC |  |
| 72 | 3V3_3 | WL_3V3 | power rail |
| 73 | REFCLK_N1 | NC |  |
| 74 | 3V3_4 | WL_3V3 | power rail |
| 75 | GND11 | GND |  |

#### J50: HDR_4X1 (HDR 1X4 SMT 2.54MM SP 330H AU; sheet 28_SINC_I3C)

| Pin | Pin name | Net | MCU pad / connection |
|---|---|---|---|
| 1 | 1 | I3C2_SCL | GPIO_AD_18 via R120 |
| 2 | 2 | I3C2_SDA | GPIO_AD_19 via R122; GPIO_AD_17 via R778(1.5K)+R142(DNP) |
| 3 | 3 | I3C2_PUR | GPIO_AD_17 via R142(DNP) |
| 4 | 4 | GND |  |

#### J49: HDR 1X2 (HDR 1X2 TH 100MIL SP 339H AU 98L; sheet 28_SINC_I3C)

| Pin | Pin name | Net | MCU pad / connection |
|---|---|---|---|
| 1 | 1 | N103911488 | D28.AC1, R768(10) |
| 2 | 2 | N103911494 | D28.AC2, R769(10) |

#### J108: HDR 1X5 (HDR 1X5 TH 100MIL SP 346H SN 118L; sheet 23_M2_Socket)

| Pin | Pin name | Net | MCU pad / connection |
|---|---|---|---|
| 1 | 1 | SPI_TXD_1V8 | GPIO_B2_01 via R2635(100)+R2642(DNP) |
| 2 | 2 | SPI_RXD_1V8 | GPIO_B2_00 via R2166(100)+R2641(DNP) |
| 3 | 3 | COEX1 | J36.COEX1 |
| 4 | 4 | COEX2 | J36.COEX2 |
| 5 | 5 | COEX3 | J36.COEX3 |

#### J8: HDR 1X12 (HDR 1X12 TH 100MIL SP 344H AU 118L; sheet 05_RT1180_Part1; DNP)

| Pin | Pin name | Net | MCU pad / connection |
|---|---|---|---|
| 1 | 1 | NVCC_BBSM | power rail |
| 2 | 2 | GND |  |
| 3 | 3 | N101209737 | GPIO_BBSM_00 |
| 4 | 4 | N101209734 | GPIO_BBSM_01 |
| 5 | 5 | N101210589 | GPIO_BBSM_02 |
| 6 | 6 | N101210586 | GPIO_BBSM_03 |
| 7 | 7 | N101210583 | GPIO_BBSM_04 |
| 8 | 8 | N101210580 | GPIO_BBSM_05 |
| 9 | 9 | N101210577 | GPIO_BBSM_06 |
| 10 | 10 | N101210571 | GPIO_BBSM_07 |
| 11 | 11 | N101210574 | GPIO_BBSM_08 |
| 12 | 12 | N101210568 | GPIO_BBSM_09 |

#### J71: CON 2X14 (CON 2X14 SKT SMT 0.8MM SP 130H AU; sheet 09_FlexSPI_Flash)

| Pin | Pin name | Net | MCU pad / connection |
|---|---|---|---|
| 1 | 1 | N105401122 | R1093(10K)→FLASH_VCC, R1094(0,DNP)→OCT_FLASH_RST_B[J93.2, J94.2, R2103(100K)→FLASH_VCC, R293(0,DNP)→N103609367] |
| 2 | 2 | FDC_ECC | TP50 |
| 3 | 3 | FLASH_VCC | power rail |
| 4 | 4 | FLASH_VCC | power rail |
| 5 | 5 | FLEXSPI1_B_CLK_8 | U66.B2 |
| 6 | 6 | FLEXSPI1_B_CLK_8 | U66.B2 |
| 7 | 7 | GND |  |
| 8 | 8 | GND |  |
| 9 | 9 | FLEXSPI1_B_SS0_8 | R1091(10K)→FLASH_VCC, U66.B1 |
| 10 | 10 | FLEXSPI1_B_DQS | GPIO_SD_B2_05 via R2157 |
| 11 | 11 | GND |  |
| 12 | 12 | GND |  |
| 13 | 13 | FLEXSPI1_B_D0_8 | U67.B1 |
| 14 | 14 | FLEXSPI1_B_D1_8 | U67.B2 |
| 15 | 15 | GND |  |
| 16 | 16 | GND |  |
| 17 | 17 | FLEXSPI1_B_D2_8 | U68.B1 |
| 18 | 18 | FLEXSPI1_B_D3_8 | U68.B2 |
| 19 | 19 | GND |  |
| 20 | 20 | GND |  |
| 21 | 21 | FLEXSPI1_B_D4 | GPIO_SD_B2_00 |
| 22 | 22 | FLEXSPI1_B_D5 | GPIO_SD_B2_01 |
| 23 | 23 | GND |  |
| 24 | 24 | GND |  |
| 25 | 25 | FLEXSPI1_B_D6 | GPIO_SD_B2_02 |
| 26 | 26 | FLEXSPI1_B_D7 | GPIO_SD_B2_03 |
| 27 | 27 | FLASH_VCC | power rail |
| 28 | 28 | FLASH_VCC | power rail |
| SH1 | 29 | GND |  |
| SH2 | 30 | GND |  |
| SH3 | 31 | GND |  |
| SH4 | 32 | GND |  |

### DNP parts by sheet

| Sheet | DNP refs |
|---|---|
| 03_Main_Power | C11, C12, C15, H1, H2, H3, H4, H5, H6, JP1, R1, R2, R13, R17 |
| 04_Power_Domain | R20, R26, R31, R34, R1041, R2154 |
| 05_RT1180_Part1 | C37, C38, J7, J8, R41, R42, R43, R52, R53, R54, R57, R58, R59, R62, R1340 |
| 06_RT1180_Part2 | R97, R125, R127, R129, R131, R132, R133, R134, R142, R1328, R2639, R2640, R2641, R2642, R2695 |
| 07_RT1180_Part3 | C88, L6, R151, R152, R153, R154, R155, R156, R157, R158, R159, R160, R161, R162, R163, R164, R165, R168, R169, R170, R171, R172, R173, R174, R175, R176, R177, R178, R179, R180, R181, R182, R183, R184, R185, R186, R187, R188, R189, R190, R191, R192, R193, R194, R195, R196, R198, R200, R201, R202, R204, R960, R1231, R1232, R1329, R1330, R2594, R2595, R2603, R2604, R2605, R2606, R2607, R2608, R2609, R2610, R2611, R2612, R2613, R2614, R2615, R2620 |
| 08_SD_Card | C92, C95, C96, R259 |
| 09_FlexSPI_Flash | R264, R266, R291, R292, R293, R296, R297, R298, R308, R312, R1094 |
| 11_SDRAM_HyperRAM | R320, R331, R336, R338, R1169, R2116, R2117, R2120, R2121, R2124, R2125, R2128, R2129, R2132, R2133 |
| 12_DMIC | R341, R348, R350, R1044, R1046, R1047, U119 |
| 13_SAI | C594, C595, C596, C597, C598, C599, C602, C603, J95, J96, R2138, R2139, R2148, R2149 |
| 14_SPDIF | J24, J27, R375, R381, T1, T2 |
| 15_PHY0_RMII_MII_ECAT0 | C176, C177, C178, C179, R391, R392, R393, R395, R800, R964, R1099, R1102, R1104, R1106, R1108, R1113, R1116, R1259, R1260, R1261, R1262, R1263, R1264, R1265, R1266, R1267, R1268, R1269, R1270, R1271, R1272, R1273, R1274, R1331, R1332, U25 |
| 16_PHY1_RGMII | C201, C202, R431, R432, R433, R435, R437, R439, R440, R441, R442, R451, R465 |
| 17_PHY2_RGMII | C223, C224, R474, R475, R477, R480, R481, R492, R495, R496, R499, R501, R503 |
| 18_PHY3_RGMII | C245, C246, R528, R529, R531, R532, R543, R547, R548, R549, R550, R554, R556 |
| 19_PHY4_RMII_MII_ECAT1 | C511, C512, C513, C514, R1171, R1173, R1174, R1177, R1179, R1181, R1275, R1276, R1277, R1278, R1279, R1280, R1297, R1298, R1299, R1300, R1301, R1302, R1303, R1304, R1305, R1306, R1307, R1308, R1309, R1310, R1311, R1312, R1333, R1334, U124 |
| 20_RGMII_MII_RMII_DC | BH12, R283, R284, TP51, TP1055, TP1056, TP1057, TP1058, TP1059, TP1060, TP1061, TP1062, TP1063, TP1064 |
| 21_USB | R623, R628, R630, R631, R634, R637, R641, R642 |
| 22_CAN | C274, C280, FL1, FL2, J34, J35, R646, R647, R655, R656 |
| 23_M2_Socket | R690, R691, R696, R697, R699 |
| 24_Boot | C577, R1900 |
| 25_MCU_Link | C323, C324, R823, R827 |
| 26_Interface_JTAG | R713, R714, R715, R716, R717, R719, R720, R735, R747, R749, R760, R763, R764, R767, R1049, R1051 |
| 28_SINC_I3C | C308, R774, R779 |
| 30_MISC | R1029, R1030, R1031, R1036, R1039, R1040 |

### All non-passive parts

| Ref | Value | Description (BOM) | Sheet | DNP |
|---|---|---|---|---|
| D1 | MM5Z5V1ST1G | DIODE ZNR -- 0.2W 5.1V AEC-Q101 SOD523 | 03_Main_Power |  |
| D2 | RB521S30 | DIODE SCH RECT 200MA 30V AEC-Q101 SOD-523 | 03_Main_Power |  |
| D3 | LED_RED-GRN | LED RED GRN DUAL 30/25MA SMT | 03_Main_Power |  |
| D4 | RB521S30 | DIODE SCH RECT 200MA 30V AEC-Q101 SOD-523 | 03_Main_Power |  |
| D5 | RB521S30 | DIODE SCH RECT 200MA 30V AEC-Q101 SOD-523 | 03_Main_Power |  |
| D6 | GREEN | LED GRN SGL 25MA 0603 | 04_Power_Domain |  |
| D7 | RED | LED ULTRA BRIGHT RED SGL 30MA 0603 | 04_Power_Domain |  |
| D8 | RB521S30 | DIODE SCH RECT 200MA 30V AEC-Q101 SOD-523 | 05_RT1180_Part1 |  |
| D9 | RB521S30 | DIODE SCH RECT 200MA 30V AEC-Q101 SOD-523 | 05_RT1180_Part1 |  |
| D10 | PESD3V3L1UB | DIODE TVS UNIDIR 3.3V 11V 4.5A AEC-Q101 SOD523 | 05_RT1180_Part1 |  |
| D11 | PESD3V3L1UB | DIODE TVS UNIDIR 3.3V 11V 4.5A AEC-Q101 SOD523 | 05_RT1180_Part1 |  |
| D12 | PESD3V3L1UB | DIODE TVS UNIDIR 3.3V 11V 4.5A AEC-Q101 SOD523 | 05_RT1180_Part1 |  |
| D13 | PESD3V3L1UB | DIODE TVS UNIDIR 3.3V 11V 4.5A AEC-Q101 SOD523 | 05_RT1180_Part1 |  |
| D14 | PESD3V3L1UB | DIODE TVS UNIDIR 3.3V 11V 4.5A AEC-Q101 SOD523 | 05_RT1180_Part1 |  |
| D15 | PESD3V3L1UB | DIODE TVS UNIDIR 3.3V 11V 4.5A AEC-Q101 SOD523 | 05_RT1180_Part1 |  |
| D16 | PESD3V3L1UB | DIODE TVS UNIDIR 3.3V 11V 4.5A AEC-Q101 SOD523 | 05_RT1180_Part1 |  |
| D17 | PESD3V3L1UB | DIODE TVS UNIDIR 3.3V 11V 4.5A AEC-Q101 SOD523 | 05_RT1180_Part1 |  |
| D18 | PESD3V3L1UB | DIODE TVS UNIDIR 3.3V 11V 4.5A AEC-Q101 SOD523 | 05_RT1180_Part1 |  |
| D19 | PESD3V3L1UB | DIODE TVS UNIDIR 3.3V 11V 4.5A AEC-Q101 SOD523 | 05_RT1180_Part1 |  |
| D20 | PESD3V3L1UB | DIODE TVS UNIDIR 3.3V 11V 4.5A AEC-Q101 SOD523 | 05_RT1180_Part1 |  |
| D21 | NUP2105L | DIODE DUAL LINE CAN BUS PROTECTOR 27V 350W SOT-23 | 22_CAN |  |
| D22 | NUP2105L | DIODE DUAL LINE CAN BUS PROTECTOR 27V 350W SOT-23 | 22_CAN |  |
| D23 | RED | LED RED SGL 20MA 0603 | 23_M2_Socket |  |
| D24 | RED | LED RED SGL 20MA 0603 | 23_M2_Socket |  |
| D25 | RB521S30 | DIODE SCH RECT 200MA 30V AEC-Q101 SOD-523 | 26_Interface_JTAG |  |
| D26 | RB521S30 | DIODE SCH RECT 200MA 30V AEC-Q101 SOD-523 | 26_Interface_JTAG |  |
| D27 | MBR120VLSFT1G | DIODE SCH RECT 1A 20V SMT | 26_Interface_JTAG |  |
| D28 | BAV99DW | DIODE PWR SW QUAD 215MA 75V SOT363 | 28_SINC_I3C |  |
| D29 | GREEN LED | LED GRN SGL 20MA SMT 0603 | 25_MCU_Link |  |
| D30 | GREEN LED | LED GRN SGL 20MA SMT 0603 | 25_MCU_Link |  |
| D31 | GREEN | LED GRN SGL 25MA 0603 | 30_MISC |  |
| D32 | RED | LED ULTRA BRIGHT RED SGL 30MA 0603 | 30_MISC |  |
| D33 | RED | LED ULTRA BRIGHT RED SGL 30MA 0603 | 30_MISC |  |
| D35 | GREEN | LED GRN SGL 25MA 0603 | 30_MISC |  |
| D37 | LED_RED-GRN | LED RED GRN DUAL 30/25MA SMT | 29_Serial_to_USB |  |
| D39 | RED | LED ULTRA BRIGHT RED SGL 30MA 0603 | 25_MCU_Link |  |
| D41 | MBR120VLSFT1G | DIODE SCH RECT 1A 20V SMT | 03_Main_Power |  |
| D42 | MBR120VLSFT1G | DIODE SCH RECT 1A 20V SMT | 03_Main_Power |  |
| D43 | MBR120VLSFT1G | DIODE SCH RECT 1A 20V SMT | 03_Main_Power |  |
| D46 | LXES1UTAA1-157 | DIODE TVS 1mA 6V DFN2 | 13_SAI |  |
| F1 | 5A/32V | FUSE FAST 5A 32V SMT | 03_Main_Power |  |
| FL1 | ACT45B-510-2P | FILTER COMMON MODE 51uH@100kHZ 200mA 50V AEC-Q200 SMT | 22_CAN | DNP |
| FL2 | ACT45B-510-2P | FILTER COMMON MODE 51uH@100kHZ 200mA 50V AEC-Q200 SMT | 22_CAN | DNP |
| J1 | HDR 2X4 | HDR 2X4 TH 100MIL CTR 344H AU 118L | 03_Main_Power |  |
| J2 | CON_1_PWR | CON 1 PWR PLUG RA TH 2.5A 20V -- 441H SN/NI | 03_Main_Power |  |
| J3 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 03_Main_Power |  |
| J4 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 04_Power_Domain |  |
| J5 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 04_Power_Domain |  |
| J6 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 05_RT1180_Part1 |  |
| J7 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 05_RT1180_Part1 | DNP |
| J8 | HDR 1X12 | HDR 1X12 TH 100MIL SP 344H AU 118L | 05_RT1180_Part1 | DNP |
| J9 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 05_RT1180_Part1 |  |
| J10 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 05_RT1180_Part1 |  |
| J11 | HDR_1X3 | HDR 1X3 TH 100MIL SP 338H AU 98L | 05_RT1180_Part1 |  |
| J12 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 05_RT1180_Part1 |  |
| J14 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 05_RT1180_Part1 |  |
| J15 | 95220030-14RRF | CON 8 SKT SD/MMC RA SMT 43MIL SP 84H AU | 08_SD_Card |  |
| J23 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 14_SPDIF |  |
| J24 | CON_2_RCA | CON 2 RCA SKT RA TH BLACK -- 512H SN | 14_SPDIF | DNP |
| J25 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 14_SPDIF |  |
| J26 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 14_SPDIF |  |
| J27 | CON_2_RCA | CON 2 RCA SKT RA TH BLACK -- 512H SN | 14_SPDIF | DNP |
| J28 | 7499211121A | CON 14 RJ-45 RA SHLD TH G/Y LEDS 50MIL SP 549H AU 140L | 15_PHY0_RMII_MII_ECAT0 |  |
| J29 | RJ-45 | CON 2X5 RJ-45 DUAL-LED SHLD RA TH 1.27MM SP 549H AU 120L | 16_PHY1_RGMII |  |
| J30 | RJ-45 | CON 2X5 RJ-45 DUAL-LED SHLD RA TH 1.27MM SP 549H AU 120L | 17_PHY2_RGMII |  |
| J31 | RJ-45 | CON 2X5 RJ-45 DUAL-LED SHLD RA TH 1.27MM SP 549H AU 120L | 18_PHY3_RGMII |  |
| J32 | 7499211121A | CON 14 RJ-45 RA SHLD TH G/Y LEDS 50MIL SP 549H AU 140L | 19_PHY4_RMII_MII_ECAT1 |  |
| J33 | USB AB 5 | CON 5 USB MICRO-AB RA SKT SMT 0.65MM SP AU | 21_USB |  |
| J34 | HDR_1X3 | HDR 1X3 TH 100MIL SP 338H AU 98L | 22_CAN | DNP |
| J35 | HDR_1X3 | HDR 1X3 TH 100MIL SP 338H AU 98L | 22_CAN | DNP |
| J36 | M.2 MINI CARD | CON 67 M.2 NGFF MINI CARD DOUBLE SIDE RA SMT 0.5MM SP 165H AU | 23_M2_Socket |  |
| J37 | BH25420B301 | CON 2X10 PLUG SHRD TH 100MIL CTR 366H AU 118L | 26_Interface_JTAG |  |
| J39 | CON 2x8 | CON 2X8 SKT SHRD TH 100MIL CTR 345H AU 126L | 26_Interface_JTAG |  |
| J41 | CON 2x6 | CON 2X6 SKT SHRD TH 100MIL CTR 345H AU 126L | 26_Interface_JTAG |  |
| J44 | CON 2x10 | CON 2X10 SKT SHRD TH 100MIL CTR 345H AU 126L | 26_Interface_JTAG |  |
| J45 | CON 2x8 | CON 2X8 SKT SHRD TH 100MIL CTR 345H AU 126L | 26_Interface_JTAG |  |
| J46 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 26_Interface_JTAG |  |
| J47 | HDR_2x12 | HDR 2X12 TH 2MM CTR 246H AU 110L | 27_Audio_Extension |  |
| J48 | HDR_2x5 | HDR 2X5 TH 2MM CTR 246H AU 110L | 27_Audio_Extension |  |
| J49 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 28_SINC_I3C |  |
| J50 | HDR_4X1 | HDR 1X4 SMT 2.54MM SP 330H AU | 28_SINC_I3C |  |
| J51 | SSM-104-L-DV | CON 2X4 SKT SMT 2.54MM CTR 300H AU | 30_MISC |  |
| J53 | USB AB 5 | CON 5 USB MICRO-AB RA SKT SMT 0.65MM SP AU | 25_MCU_Link |  |
| J56 | HDR 2X5 | HDR 2X5 TH 50MIL CTR 222H AU 90L | 25_MCU_Link |  |
| J57 | HDR_1X3 | HDR 1X3 TH 100MIL SP 338H AU 98L | 08_SD_Card |  |
| J58 | HDR_1X3 | HDR 1X3 TH 100MIL SP 338H AU 98L | 09_FlexSPI_Flash |  |
| J59 | HDR_1X3 | HDR 1X3 TH 100MIL SP 338H AU 98L | 09_FlexSPI_Flash |  |
| J60 | USB AB 5 | CON 5 USB MICRO-AB RA SKT SMT 0.65MM SP AU | 29_Serial_to_USB |  |
| J62 | SKT_1X8 | CON 1X8 SKT TH 100MIL SP 344H AU 118L | 30_MISC |  |
| J63 | HDR_1X3 | HDR 1X3 TH 100MIL SP 338H AU 98L | 18_PHY3_RGMII |  |
| J65 | HDR_1X3 | HDR 1X3 TH 100MIL SP 338H AU 98L | 17_PHY2_RGMII |  |
| J67 | HDR 2X6 | HDR 2X6 TH 100MIL CTR 344H AU 118L | 12_DMIC |  |
| J68 | USB AB 5 | CON 5 USB MICRO-AB RA SKT SMT 0.65MM SP AU | 21_USB |  |
| J69 | HDR 2X10 | HDR 2X10 TH 100MIL CTR 344H AU 118L | 26_Interface_JTAG |  |
| J70 | SKT_1X8 | CON 1X8 SKT TH 100MIL SP 344H AU 118L | 30_MISC |  |
| J71 | CON 2X14 | CON 2X14 SKT SMT 0.8MM SP 130H AU | 09_FlexSPI_Flash |  |
| J72 | HDR_1X3 | HDR 1X3 TH 100MIL SP 338H AU 98L | 17_PHY2_RGMII |  |
| J73 | HDR_1X3 | HDR 1X3 TH 100MIL SP 338H AU 98L | 18_PHY3_RGMII |  |
| J75 | HDR_1X3 | HDR 1X3 TH 100MIL SP 338H AU 98L | 09_FlexSPI_Flash |  |
| J76 | HDR_1X3 | HDR 1X3 TH 100MIL SP 338H AU 98L | 08_SD_Card |  |
| J77 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 05_RT1180_Part1 |  |
| J78 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 23_M2_Socket |  |
| J79 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 23_M2_Socket |  |
| J80 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 23_M2_Socket |  |
| J81 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 23_M2_Socket |  |
| J88 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 24_Boot |  |
| J89 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 24_Boot |  |
| J90 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 24_Boot |  |
| J91 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 24_Boot |  |
| J92 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 24_Boot |  |
| J93 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 24_Boot |  |
| J94 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 24_Boot |  |
| J95 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 13_SAI | DNP |
| J96 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 13_SAI | DNP |
| J97 | HDR_1X2 | HDR 1X2 TH 50MIL SP 165H AU 91L | 13_SAI |  |
| J98 | HDR_1X2 | HDR 1X2 TH 50MIL SP 165H AU 91L | 13_SAI |  |
| J99 | HDR_1X2 | HDR 1X2 TH 50MIL SP 165H AU 91L | 13_SAI |  |
| J100 | HDR_1X2 | HDR 1X2 TH 50MIL SP 165H AU 91L | 13_SAI |  |
| J101 | Audio Jack | CON 1 AUD JACK 3.5MM RA TH 205H SN 86L | 13_SAI |  |
| J102 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 24_Boot |  |
| J103 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 24_Boot |  |
| J104 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 24_Boot |  |
| J105 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 23_M2_Socket |  |
| J108 | HDR 1X5 | HDR 1X5 TH 100MIL SP 346H SN 118L | 23_M2_Socket |  |
| J134 | QSH-030-01-L-D-A-K-TR | CON 2X30 SKT SMT 0.5MM SP 120H AU  MOUNTING HOLES TO MATE CABLE HQCD-030-15.00-TBL-TBR-1-SDB | 20_RGMII_MII_RMII_DC |  |
| J135 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 04_Power_Domain |  |
| JP1 | SHORT_100mil | CON 2 JUMPER MALE 2.54MM SP 157H AU | 03_Main_Power | DNP |
| JP2 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 25_MCU_Link |  |
| JP3 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 25_MCU_Link |  |
| JP4 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 25_MCU_Link |  |
| JP5 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 25_MCU_Link |  |
| JP6 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 25_MCU_Link |  |
| JP7 | HDR 1X2 | HDR 1X2 TH 100MIL SP 339H AU 98L | 25_MCU_Link |  |
| L1 | 1uH | IND PWR 1UH@100KHZ 2.6A 30% SMT | 03_Main_Power |  |
| L2 | 120 Ohm | IND FER BEAD 120 OHM@100MHZ 0.5A 25% 0402 | 04_Power_Domain |  |
| L3 | 120 Ohm | IND FER BEAD 120 OHM@100MHZ 0.5A 25% 0402 | 05_RT1180_Part1 |  |
| L4 | 120 Ohm | IND FER BEAD 120 OHM@100MHZ 0.5A 25% 0402 | 05_RT1180_Part1 |  |
| L5 | 4.7uH | IND PWR 4.7uH@100kHz 1.55A 20% SMT | 05_RT1180_Part1 |  |
| L6 | 120 Ohm | IND FER BEAD 120 OHM@100MHZ 0.5A 25% 0402 | 07_RT1180_Part3 | DNP |
| L7 | 120 Ohm | IND FER BEAD 120 OHM@100MHZ 0.5A 25% 0402 | 07_RT1180_Part3 |  |
| L8 | 120 Ohm | IND FER BEAD 120 OHM@100MHZ 0.5A 25% 0402 | 07_RT1180_Part3 |  |
| L9 | 120 Ohm | IND FER BEAD 120 OHM@100MHZ 0.5A 25% 0402 | 11_SDRAM_HyperRAM |  |
| L15 | 300Ohms@100MHz | IND FER BEAD 300Ohms@100MHz 2A 25% 0603 | 21_USB |  |
| L16 | 90OHM | IND CHK 90 OHM@100MHZ 330MA 25% 0805 | 21_USB |  |
| L18 | 300Ohms@100MHz | IND FER BEAD 300Ohms@100MHz 2A 25% 0603 | 21_USB |  |
| L19 | 90OHM | IND CHK 90 OHM@100MHZ 330MA 25% 0805 | 21_USB |  |
| L21 | 90OHM | IND CHK 90 OHM@100MHZ 330MA 25% 0805 | 23_M2_Socket |  |
| L22 | 120 Ohm | IND FER BEAD 120 OHM@100MHZ 0.5A 25% 0402 | 28_SINC_I3C |  |
| L23 | 4.7uH | IND -- 4.7uH@1MHZ 800mA 20% 0805 | 25_MCU_Link |  |
| L24 | 330 OHM | IND FER BEAD 330OHM@100MHZ 2.5A -- SMT | 25_MCU_Link |  |
| L25 | 300Ohms@100MHz | IND FER BEAD 300Ohms@100MHz 2A 25% 0603 | 25_MCU_Link |  |
| L29 | BLM18KG121TZ1 | IND FER BEAD 120OHM@100MHZ 3A 25% AEC-Q200 0603 | 29_Serial_to_USB |  |
| L33 | 120 Ohm | IND FER BEAD 120 OHM@100MHZ 0.5A 25% 0402 | 23_M2_Socket |  |
| L34 | 120 Ohm | IND FER BEAD 120 OHM@100MHZ 0.5A 25% 0402 | 15_PHY0_RMII_MII_ECAT0 |  |
| L36 | 120 Ohm | IND FER BEAD 120 OHM@100MHZ 0.5A 25% 0402 | 19_PHY4_RMII_MII_ECAT1 |  |
| L37 | 120 Ohm | IND FER BEAD 120 OHM@100MHZ 0.5A 25% 0402 | 13_SAI |  |
| L38 | 120 Ohm | IND FER BEAD 120 OHM@100MHZ 0.5A 25% 0402 | 13_SAI |  |
| P2 | POM-2244P-C3310-2-R | AUDIO DEVICE MIC ELECTRET 0.5MA 2V -44+/-3DB 2.2KOHM 6MM TH | 13_SAI |  |
| Q1 | FDMA530PZ | TRAN PMOS PWR 30V 6.8A | 03_Main_Power |  |
| Q2 | FDMA530PZ | TRAN PMOS PWR 30V 6.8A | 03_Main_Power |  |
| Q3 | MMBT3906TT1G | TRAN PNP GEN AMP 200MA 40V AEC-Q101 SC75 | 03_Main_Power |  |
| Q4 | BSH111BK | TRAN NMOS SW FET 55V 210mA SOT23 | 03_Main_Power |  |
| Q5 | 2SK3018 | TRANS MOSFET N-CH 30V .1A SOT-323 | 04_Power_Domain |  |
| Q6 | IRLML6401 | TRAN PMOS PWR 12V 4.3A SOT23 | 04_Power_Domain |  |
| Q7 | BC817-40LT1G | TRAN NPN GEN 45V 0.5A SOT-23 | 04_Power_Domain |  |
| Q8 | BC817-40LT1G | TRAN NPN GEN 45V 0.5A SOT-23 | 04_Power_Domain |  |
| Q11 | 2SK3018 | TRANS MOSFET N-CH 30V .1A SOT-323 | 21_USB |  |
| Q12 | 2SK3018 | TRANS MOSFET N-CH 30V .1A SOT-323 | 21_USB |  |
| Q15 | BSS138 | TRAN NMOS PWR 200mA 50V AEC-Q101 SOT23 | 25_MCU_Link |  |
| Q19 | BC817-40LT1G | TRAN NPN GEN 45V 0.5A SOT-23 | 30_MISC |  |
| Q20 | BC817-40LT1G | TRAN NPN GEN 45V 0.5A SOT-23 | 30_MISC |  |
| Q21 | BC817-40LT1G | TRAN NPN GEN 45V 0.5A SOT-23 | 30_MISC |  |
| Q23 | BC817-40LT1G | TRAN NPN GEN 45V 0.5A SOT-23 | 30_MISC |  |
| SW1 | EG2209A | SW DPDT SLD 0.1A 12V L=4 TH | 03_Main_Power |  |
| SW2 | 430152050826 | SW SPST PB NO 50MA 12V SMT | 04_Power_Domain |  |
| SW3 | 430152050826 | SW SPST PB NO 50MA 12V SMT | 04_Power_Domain |  |
| SW4 | 430152050826 | SW SPST PB NO 50MA 12V SMT | 04_Power_Domain |  |
| SW5 | 416131160804 | SW DIP 4 POS 0.025A@24VDC SMT | 24_Boot |  |
| SW6 | TL1015AF160QG | SW SPST PB 50MA 12V SMT | 25_MCU_Link |  |
| SW7 | 430152050826 | SW SPST PB NO 50MA 12V SMT | 04_Power_Domain |  |
| SW8 | 430152050826 | SW SPST PB NO 50MA 12V SMT | 04_Power_Domain |  |
| T1 | TTWB1010L | XFMR SMT 780UH/780UH/250MA WIDEBAND XFMR6_6.6X6.2 | 14_SPDIF | DNP |
| T2 | TTWB1010L | XFMR SMT 780UH/780UH/250MA WIDEBAND XFMR6_6.6X6.2 | 14_SPDIF | DNP |
| TVS1 | ESD5B5.0ST1G | DIODE SUPPRESSOR 16A@30NS 5V@1UA SOD-523 | 03_Main_Power |  |
| U1 | MP2143DJ | IC SYNC STEP-DOWN SW 1.2MHZ 0.6V 3A 2.5-5.5V TSOT23-8 | 03_Main_Power |  |
| U2 | UM805RE | IC VOLT MONITOR 2.63V VTH RST 1-5.5V SOT143 | 03_Main_Power |  |
| U3 | UM1750S-00 | IC VREG LDO ADJ 1-5V 350mA 2.5-6V SOT23-5 | 04_Power_Domain |  |
| U4 | AMS1117-1.8 | IC VREG LDO 1.8V 1A  SOT-223 | 04_Power_Domain |  |
| U5 | UM1750S-00 | IC VREG LDO ADJ 1-5V 350mA 2.5-6V SOT23-5 | 04_Power_Domain |  |
| U10 | W25Q128JWSIQ | IC MEM SERIAL FLASH NOR DUAL/QUAD SPI 128MBIT 133MHz 1.7-1.95V SOIC8 | 09_FlexSPI_Flash |  |
| U11 | MT35XU512ABA2G12-0AAT | IC MEM FLASH SERIAL 512Mb 1.7-2.0V AEC-Q100 T-PBGA24 | 09_FlexSPI_Flash |  |
| U12 | W25Q128JWSIQ | IC MEM SERIAL FLASH NOR DUAL/QUAD SPI 128MBIT 133MHz 1.7-1.95V SOIC8 | 09_FlexSPI_Flash |  |
| U13 | MX25L4006EM2R-12G | IC MEM FLASH SPI 4MBIT 86MHZ 2.7-3.6V AUTOMOTIVE SOP8 | 10_LPSPI_Flash |  |
| U14 | W9825G6KH | IC MEM SDRAM 4Mx16bitsx4 200MHZ/CL3 or 133MHz/CL2 5mA 3.3V TSOPII-54 | 11_SDRAM_HyperRAM |  |
| U15 | W956A8MBYA5K | IC MEM HYPER RAM 64MB 200MHz 3V TFBGA24 | 11_SDRAM_HyperRAM |  |
| U16 | W9825G6KH | IC MEM SDRAM 4Mx16bitsx4 200MHZ/CL3 or 133MHz/CL2 5mA 3.3V TSOPII-54 | 11_SDRAM_HyperRAM |  |
| U22 | NC7WV04L6X | IC INVERTER ULP-A DUAL 0.93.6V MICROPAK6 | 14_SPDIF |  |
| U23 | NL17SZ126DF | IC BUF TS 1.65-5.5V SOT-353 | 14_SPDIF |  |
| U25 | SRV05-4 | DIODE TVS ARRAY 12A 5V 300W SOT23_S6 | 15_PHY0_RMII_MII_ECAT0 | DNP |
| U26 | IP4292CZ10-TBR | DIODE ESD TVS ARRAY USB2 USB3 5.5V 4A DFN2510A-10 | 16_PHY1_RGMII |  |
| U27 | RTL8211FDI-CG | IC XCVR ETH Industrial 10/100/1000MBPS RGMII 3.3V/2.5V/1.8V/1.5V QFN40 | 16_PHY1_RGMII |  |
| U28 | IP4292CZ10-TBR | DIODE ESD TVS ARRAY USB2 USB3 5.5V 4A DFN2510A-10 | 16_PHY1_RGMII |  |
| U29 | RTL8211FDI-CG | IC XCVR ETH Industrial 10/100/1000MBPS RGMII 3.3V/2.5V/1.8V/1.5V QFN40 | 17_PHY2_RGMII |  |
| U30 | IP4292CZ10-TBR | DIODE ESD TVS ARRAY USB2 USB3 5.5V 4A DFN2510A-10 | 17_PHY2_RGMII |  |
| U31 | IP4292CZ10-TBR | DIODE ESD TVS ARRAY USB2 USB3 5.5V 4A DFN2510A-10 | 17_PHY2_RGMII |  |
| U32 | IP4292CZ10-TBR | DIODE ESD TVS ARRAY USB2 USB3 5.5V 4A DFN2510A-10 | 18_PHY3_RGMII |  |
| U33 | IP4292CZ10-TBR | DIODE ESD TVS ARRAY USB2 USB3 5.5V 4A DFN2510A-10 | 18_PHY3_RGMII |  |
| U34 | RTL8211FDI-CG | IC XCVR ETH Industrial 10/100/1000MBPS RGMII 3.3V/2.5V/1.8V/1.5V QFN40 | 18_PHY3_RGMII |  |
| U37 | NX5P3090UK | IC USB PD TYPE C CURRENT LIMITED PWR SW 2.5-5.5V WLCSP12 | 21_USB |  |
| U38 | RClamp0854P.TCT | DIODE TVS ARRAY 3 5.5V SLP1616P6 | 21_USB |  |
| U39 | NX5P3090UK | IC USB PD TYPE C CURRENT LIMITED PWR SW 2.5-5.5V WLCSP12 | 21_USB |  |
| U40 | RClamp0854P.TCT | DIODE TVS ARRAY 3 5.5V SLP1616P6 | 21_USB |  |
| U41 | TJA1057GT/3 | IC XCVR CAN 4.75-5.25V/2.95-5.25V AEC-Q100 SO8 | 22_CAN |  |
| U42 | TJA1057GT/3 | IC XCVR CAN 4.75-5.25V/2.95-5.25V AEC-Q100 SO8 | 22_CAN |  |
| U43 | 74AVC8T245PW | IC VXLTR 8BIT TS 1.2-3.6V TSSOP-24 | 23_M2_Socket |  |
| U44 | 74AVC8T245PW | IC VXLTR 8BIT TS 1.2-3.6V TSSOP-24 | 23_M2_Socket |  |
| U45 | AMC1106M05DWV | IC MODULATOR DELTA-SIGMA 16BIT 3.3-5V SOIC8 | 28_SINC_I3C |  |
| U46 | LSM6DSOXTR | IC 3D ACCELEROMETER GYRO 1.71-3.6V LGA14 | 28_SINC_I3C |  |
| U48 | 24LC32A | IC MEM EEPROM 32KBIT I2C 2.5-5.5V TSSOP8 | 15_PHY0_RMII_MII_ECAT0 |  |
| U51 | PRTR5V0U2X | IC USB ESD PROTECTION 8KV SOT143 | 25_MCU_Link |  |
| U52 | NX5P3090UK | IC USB PD TYPE C CURRENT LIMITED PWR SW 2.5-5.5V WLCSP12 | 25_MCU_Link |  |
| U55 | LPC55S69JEV98 | IC MCU ARM FLASH 640KB SRAM 320KB 1.8-3.6V VFBGA 98 | 25_MCU_Link |  |
| U56 | 74LVC1T45GW,125 | IC XCVR XLATING DUAL 3-STATE 1.2- 5.5V TSSOP6 | 25_MCU_Link |  |
| U57 | 74LVC1T45GW,125 | IC XCVR XLATING DUAL 3-STATE 1.2- 5.5V TSSOP6 | 25_MCU_Link |  |
| U58 | SN74LVC2T45 | IC XCVR DUAL BIT 1.65-5.5V VSSOP8 | 25_MCU_Link |  |
| U59 | 74LVC1T45GW,125 | IC XCVR XLATING DUAL 3-STATE 1.2- 5.5V TSSOP6 | 25_MCU_Link |  |
| U60 | NX3DV2567GU | IC LIN SW 4PDT 1.4-4.3V XQFN16 | 25_MCU_Link |  |
| U61 | 74AVC4TD245BQ | IC DUAL SUPPLY XCVR XLTR 4BIT 0-3.6V DHVQFN16 | 25_MCU_Link |  |
| U62 | XC6206P332PR | IC VREG LDO 3.3V 200mA 1.8-6V SOT89-3 | 25_MCU_Link |  |
| U63 | TMUX136MRSER | IC DUAL SPDT POWER 6GHz 2.3-4.8V UQFN10 | 08_SD_Card |  |
| U64 | TMUX136MRSER | IC DUAL SPDT POWER 6GHz 2.3-4.8V UQFN10 | 08_SD_Card |  |
| U65 | TMUX136MRSER | IC DUAL SPDT POWER 6GHz 2.3-4.8V UQFN10 | 08_SD_Card |  |
| U66 | TMUX136MRSER | IC DUAL SPDT POWER 6GHz 2.3-4.8V UQFN10 | 09_FlexSPI_Flash |  |
| U67 | TMUX136MRSER | IC DUAL SPDT POWER 6GHz 2.3-4.8V UQFN10 | 09_FlexSPI_Flash |  |
| U68 | TMUX136MRSER | IC DUAL SPDT POWER 6GHz 2.3-4.8V UQFN10 | 09_FlexSPI_Flash |  |
| U69 | TMUX136MRSER | IC DUAL SPDT POWER 6GHz 2.3-4.8V UQFN10 | 09_FlexSPI_Flash |  |
| U70 | TMUX136MRSER | IC DUAL SPDT POWER 6GHz 2.3-4.8V UQFN10 | 09_FlexSPI_Flash |  |
| U71 | TMUX136MRSER | IC DUAL SPDT POWER 6GHz 2.3-4.8V UQFN10 | 09_FlexSPI_Flash |  |
| U72 | FT232RQ | IC XCVR USB TO UART CTLR 3.3-5.25V QFN32 | 29_Serial_to_USB |  |
| U73 | SN74LVC2G126 | IC BUF DUAL TS 1.65-5.5V SSOP8 | 29_Serial_to_USB |  |
| U74 | RClamp0854P.TCT | DIODE TVS ARRAY 3 5.5V SLP1616P6 | 29_Serial_to_USB |  |
| U96 | TMUX136MRSER | IC DUAL SPDT POWER 6GHz 2.3-4.8V UQFN10 | 18_PHY3_RGMII |  |
| U97 | TMUX136MRSER | IC DUAL SPDT POWER 6GHz 2.3-4.8V UQFN10 | 18_PHY3_RGMII |  |
| U98 | TMUX136MRSER | IC DUAL SPDT POWER 6GHz 2.3-4.8V UQFN10 | 18_PHY3_RGMII |  |
| U99 | TMUX136MRSER | IC DUAL SPDT POWER 6GHz 2.3-4.8V UQFN10 | 18_PHY3_RGMII |  |
| U100 | TMUX136MRSER | IC DUAL SPDT POWER 6GHz 2.3-4.8V UQFN10 | 18_PHY3_RGMII |  |
| U101 | TMUX136MRSER | IC DUAL SPDT POWER 6GHz 2.3-4.8V UQFN10 | 18_PHY3_RGMII |  |
| U103 | TMUX136MRSER | IC DUAL SPDT POWER 6GHz 2.3-4.8V UQFN10 | 17_PHY2_RGMII |  |
| U106 | TMUX136MRSER | IC DUAL SPDT POWER 6GHz 2.3-4.8V UQFN10 | 17_PHY2_RGMII |  |
| U115 | FXLS8974CFR3 | IC ACCELEROMETER 3-AXIS 12BIT 1.71-3.6V AEC-Q100 DFN10 | 30_MISC |  |
| U116 | SPH0641LM4H-1 | MICROPHONE DIGITAL ZERO HEIGHT SISONIC 64DB -0.3-5V SMT | 12_DMIC |  |
| U117 | SPH0641LM4H-1 | MICROPHONE DIGITAL ZERO HEIGHT SISONIC 64DB -0.3-5V SMT | 12_DMIC |  |
| U118 | SPH0641LM4H-1 | MICROPHONE DIGITAL ZERO HEIGHT SISONIC 64DB -0.3-5V SMT | 12_DMIC |  |
| U119 | SPH0641LM4H-1 | MICROPHONE DIGITAL ZERO HEIGHT SISONIC 64DB -0.3-5V SMT | 12_DMIC | DNP |
| U121 | RTL8201FI-VC-CG | IC SINGLE CHIP/PORT 10/100M ETHERNET 2.97-3.63V QFN32 | 15_PHY0_RMII_MII_ECAT0 |  |
| U123 | RTL8201FI-VC-CG | IC SINGLE CHIP/PORT 10/100M ETHERNET 2.97-3.63V QFN32 | 19_PHY4_RMII_MII_ECAT1 |  |
| U124 | SRV05-4 | DIODE TVS ARRAY 12A 5V 300W SOT23_S6 | 19_PHY4_RMII_MII_ECAT1 | DNP |
| U125 | NTS0102 | IC XCVR 2-BIT 1.65-3.6V/2.3-5.5V TSSOP8 | 16_PHY1_RGMII |  |
| U126 | NTS0102 | IC XCVR 2-BIT 1.65-3.6V/2.3-5.5V TSSOP8 | 23_M2_Socket |  |
| U312 | DMG1016V-7 | TRAN N/PMOS DUAL 20V AEC-Q101 SOT-563 | 05_RT1180_Part1 |  |
| U356 | UM803RS | IC VOLT MONITOR 2.63V RST VTH 1-5.5V AUTO SOT-23 | 24_Boot |  |
| U361 | 74LVC07APW | IC BUF HEX 1.65-5.5V TSSOP14 | 24_Boot |  |
| U362 | 74LVC1G07GW-Q100 | IC BUF NON-INV SGL 1.65-5.5V AEC-Q100 TSSOP5 | 24_Boot |  |
| U365 | 74LVC1G07GW-Q100 | IC BUF NON-INV SGL 1.65-5.5V AEC-Q100 TSSOP5 | 24_Boot |  |
| U366 | 74LVC1G07GW-Q100 | IC BUF NON-INV SGL 1.65-5.5V AEC-Q100 TSSOP5 | 24_Boot |  |
| U369 | WM8962BECSN/R | IC AUDIO CODEC 24BIT DAC 2 CH ADC 1.8V BGA49 | 13_SAI |  |
| U410 | 74LVC1G07GW-Q100 | IC BUF NON-INV SGL 1.65-5.5V AEC-Q100 TSSOP5 | 16_PHY1_RGMII |  |
| U416 | 74LVC1G07GW-Q100 | IC BUF NON-INV SGL 1.65-5.5V AEC-Q100 TSSOP5 | 16_PHY1_RGMII |  |
| U417 | 74LVC1G07GW-Q100 | IC BUF NON-INV SGL 1.65-5.5V AEC-Q100 TSSOP5 | 06_RT1180_Part2 |  |
| U418 | 74LVC1G07GW-Q100 | IC BUF NON-INV SGL 1.65-5.5V AEC-Q100 TSSOP5 | 06_RT1180_Part2 |  |
| X1 | 25MHz | XTAL 25MHz 13PF 5x3.2mm SMT | 16_PHY1_RGMII |  |
| X2 | 25MHz | XTAL 25MHz 13PF 5x3.2mm SMT | 17_PHY2_RGMII |  |
| X3 | 25MHz | XTAL 25MHz 13PF 5x3.2mm SMT | 18_PHY3_RGMII |  |
| X4 | 25MHz | XTAL 25MHz 13PF 5x3.2mm SMT | 15_PHY0_RMII_MII_ECAT0 |  |
| X6 | 25MHz | XTAL 25MHz 13PF 5x3.2mm SMT | 19_PHY4_RMII_MII_ECAT1 |  |
| Y1 | 32.768KHZ | XTAL 32.768KHZ 7PF 20PPM -- SMT | 05_RT1180_Part1 |  |
| Y2 | 24MHz | XTAL 24MHz -- 20PPM 8pF SMT | 05_RT1180_Part1 |  |
| Y3 | 32.7680KHZ | OSC 32.7680KHZ FIXED 1.2-5.5V SMT | 23_M2_Socket |  |
| Y4 | 16 MHz | XTAL 16MHZ -- 2520 SMD | 25_MCU_Link |  |

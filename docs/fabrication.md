# Fabrication data

Manufacturer: JLCPCB. Limits from the [capabilities page](https://jlcpcb.com/capabilities/pcb-capabilities), stackup and trace widths from the [impedance calculator](https://jlcpcb.com/pcb-impedance-calculator), both read on 2026-12-24. The third column is what my previous board, [a7-ddr3-dut](https://github.com/Tuni5/a7-ddr3-dut), really uses (6 layers, made by JLCPCB).

## Vias

| Via | JLCPCB | a7-ddr3-dut | PolarSoCket |
|---|---|---|---|
| Standard | no surcharge from 0.2 mm hole and 0.45 mm diameter | 0.5 / 0.2 mm, 574 pieces | **0.4 / 0.2 mm** |
| Under the BGA | below 0.45 mm diameter and 0.15 mm holes cost extra | 0.3 / 0.15 mm, 145 pieces | **0.4 / 0.2 mm**, the same via everywhere |
| Blind, buried | not used | none | none |

Why 0.4 mm:

- The decoupling capacitors sit under the FPGA with the via in the pad. An 0201 pad is 0.46 x 0.4 mm, so a 0.4 mm via stays inside it and a 0.45 mm via sticks out by 0.025 mm on each side.
- A 0.4 mm via in the centre of every capacitor pad leaves at least 0.11 mm to the FPGA pads.
- Vias in pads are filled and capped, which JLCPCB includes from 6 layers on.
- The surcharge against 0.45 mm is about 35 USD for five boards: the smaller via and the 4-wire Kelvin test that comes with it (JLCPCB quote, 10 layers, 92 x 143 mm, 2026-12-24).
- A 0.3 / 0.15 mm via would not add a second trace between two vias: JLCPCB wants 0.2 mm from the via hole to copper, and two 0.1 mm traces need 0.55 mm where 0.5 mm is available.

Tracks of the power nets start with 0.15 mm on the outer layers inside the FPGA and LPDDR4 outlines. All LPDDR4 tracks are 0.1 mm wide (rules in `polarsocket.kicad_dru`).

## Limits

| | JLCPCB | a7-ddr3-dut rules | PolarSoCket rules |
|---|---|---|---|
| Trace / space | 0.09 / 0.09 mm | 0.1 / 0.1 mm | 0.1 / 0.1 mm |
| Trace width tolerance | ±20 % | | |
| Impedance tolerance | ±10 % | | |
| Via hole to track, via hole to inner copper | 0.2 mm | 0.254 mm | 0.2 mm |
| Plated pad hole to track | 0.28 mm, better 0.35 mm | 0.254 mm | 0.28 mm |
| Plated pad hole to inner copper | 0.3 mm | 0.254 mm | 0.3 mm |
| Via hole to via hole | 0.2 mm | 0.25 mm | 0.2 mm |
| Pad hole to pad hole | 0.45 mm | 0.25 mm | 0.45 mm |
| Copper to routed edge | 0.2 mm | 0.3 mm | 0.3 mm |
| Hole tolerance, plated | +0.13 / -0.08 mm | | |
| Outline tolerance | ±0.2 mm, ±0.1 mm on request | | |
| Board thickness tolerance | ±10 % | | |
| Solder mask bridge | 0.1 mm, black and white 0.13 mm | | green, not black |
| Silkscreen | line 0.15 mm, text 1.0 mm | 0.7 mm text | 0.8 mm text, 0.15 mm line |
| Surface finish, 6 layers and up | ENIG or OSP | | ENIG |

The limits are set in `polarsocket.kicad_pro` and `polarsocket.kicad_dru`, so DRC checks them. Silkscreen text at 0.8 mm is below the JLCPCB recommendation.

## Stackup JLC10161H-2116

10 layers, 1.57 mm, through vias only. Marked "Standard" by JLCPCB, the variants 2116A and 1080A are marked "Special".

| Layer | Use | Copper | Distance to next layer |
|---|---|---|---|
| L1 | Signal | 0.035 mm | 0.1194 mm prepreg |
| L2 | GND | 0.0152 mm | 0.2 mm core |
| L3 | Signal | 0.0152 mm | 0.1118 mm prepreg |
| L4 | GND | 0.0152 mm | 0.2 mm core |
| L5 | Power | 0.0152 mm | 0.1118 mm prepreg |
| L6 | Power | 0.0152 mm | 0.2 mm core |
| L7 | GND | 0.0152 mm | 0.1118 mm prepreg |
| L8 | Signal | 0.0152 mm | 0.2 mm core |
| L9 | GND | 0.0152 mm | 0.1194 mm prepreg |
| L10 | Signal | 0.035 mm | |

a7-ddr3-dut has six layers with 0.0994 mm between L1 and L2. The distance here is larger, so its trace widths cannot be copied.

## Trace width / gap

| Target | L1, L10 | L3, L8 | Used for |
|---|---|---|---|
| 50 Ω | 0.186 mm | 0.121 mm | general |
| 40 Ω | 0.288 mm | 0.185 mm | not used: the LPDDR4 data and address tracks are 0.1 mm wide |
| 80 Ω pair | | 0.164 / 0.203 mm | not used: the LPDDR4 strobes and clock are 0.1 mm wide |
| 85 Ω pair | 0.183 / 0.15 mm | | PCIe |
| 90 Ω pair | 0.161 / 0.15 mm | | USB |
| 100 Ω pair | 0.121 / 0.15 mm | 0.103 / 0.203 mm | SGMII, Ethernet, reference clocks |

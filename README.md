<p align="center"><img src="docs/logo.svg" width="150" alt="Polarsocket logo: a Christmas stocking with a snowflake"></p>

# Polarsocket ❄️🧦

**A RISC-V Linux single-board computer built on the PolarFire SoC, with an M.2 socket for the SSD under test.**

Polar for PolarFire, socket for the SSD, and yes, there will be a sock on the silkscreen.

> **Status: rev A, work in progress.** The schematic is complete and passes ERC without errors. Placement is planned, routing is next. No board has been built or tested yet.

[![Planned placement of the larger parts on the 143 x 92 mm board](tools/placement_map/placement_rev_A.png)](https://tonyfrank.com/lab/place-the-board/)

**[Open the interactive placement map](https://tonyfrank.com/lab/place-the-board/)**, the tool I use to plan the layout. It counts trace length, crossings and power paths while parts are moved.

## What it does

Polarsocket is a standalone PCIe host. It powers an NVMe SSD from an adjustable rail, measures its current, and is meant to look at the eye of the PCIe lanes with the receive eye monitor built into the FPGA transceivers. No PC required.

Everything around that is a regular Linux-capable SBC.

## Hardware

| | |
|---|---|
| SoC | Microchip PolarFire SoC MPFS025T-FCVG484E, 64-bit RISC-V cores plus FPGA fabric |
| Memory | 1 GB LPDDR4, x32 |
| SSD | M.2 Key M 2280, PCIe Gen2 x4, FPGA is the root port |
| SSD supply | 2.0 to 3.40 V, 3 A, set by a DAC, switchable, current and voltage monitored |
| Network | Gigabit Ethernet, RTL8211FS over SGMII |
| USB | USB-C 2.0 High Speed, dual-role; second USB-C as serial console |
| Storage | microSD (4-bit), 128 Mbit SPI flash |
| Expansion | 40-pin header with Raspberry Pi pinout, 22 GPIOs at 3.3 V |
| Debug | FlashPro JTAG header, reset button, status LED, test points on the supply rails |
| Power | 12 V barrel jack; TI regulators TPS54561, TPS62823 and TPS56C215 with an LM3880 sequencer |
| Board | 143 x 92 mm, 8 layers (JLC08161H-3313), four M3 holes |

The SSD rail is limited in hardware: the DAC can only lower the voltage, so with working parts no software setting can push it above 3.465 V. The low end is deliberately far below the 3.135 V that M.2 SSDs are specified for, so the voltage at which a drive really gives up can be found.

> **Undervoltage can destroy data on the SSD.** Use test drives only, and set the DAC before enabling the rail.

## Files

| Path | Content |
|---|---|
| `polarsocket.kicad_pro` | KiCad 10 project, open this one |
| `polarsocket.kicad_sch` | Top-level schematic, opens all sub-sheets |
| `sheets/` | The 11 sub-sheets |
| `lib/` | Project symbols and footprints |
| [`docs/polarsocket_rev_A_schematic.pdf`](docs/polarsocket_rev_A_schematic.pdf) | Schematic as PDF |
| [`tools/`](tools/) | Helpers built for this project, including the interactive placement map |

The map can also export the part positions as a KiCad script.

## Design notes

- **Every part cites its source.** Symbols carry the fields `MPN`, `Source` and, where the circuit differs from the reference design, `Deviation`. Each sheet ends with a short list of sources and reasons.
- **PCIe lanes are reversed on purpose.** FPGA lane 0 goes to slot lane 3 and so on, which untangles the routing. The PolarFire PCIe block reverses x4 and x2 links automatically.
- **Power supply reused from my own board.** 5 V, 3.3 V, 1.8 V, 1.1 V and the sequencer are the circuits of my [DDR3-DUT](https://github.com/Tuni5/a7-ddr3-dut). Only the 1.0 V core needed a larger regulator.
- **LPDDR4 data bits are wired 1:1.** Microchip does not support DQ swapping for LPDDR4 on this device.

## Open points

- [ ] PCB layout and routing
- [ ] Add the missing footprints: M.2 connector, SSD standoff, USB-C receptacles, RJ45, reset button, 1.0 V LDO, USB-C controller and three clock parts
- [ ] Update the placement map: it still shows the previous regulators
- [ ] Pick the parts still marked `TBD` in the `MPN` field
- [ ] Confirm that x2 SSDs train on the reversed slot
- [ ] Measure the regulator loop response on the first prototype
- [ ] Sock on the silkscreen

## Credits

The circuit builds on the [BeagleV-Fire](https://github.com/beagleboard/beaglev-fire) by the BeagleBoard.org Foundation, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It was redrawn and modified; the changes are listed on each sheet. The Microchip Icicle Kit served as a second reference. The power supply comes from my DDR3-DUT, which is itself derived from Antmicro's [Artix DC-SCM](https://openhardware.antmicro.com/boards/artix-dc-scm/). The footprints in `lib/antmicro.pretty` are by [Antmicro](https://github.com/antmicro/hardware-components), Apache License 2.0.

PolarFire is a trademark of Microchip Technology Inc. This is an independent project, not affiliated with or endorsed by Microchip, BeagleBoard.org or Raspberry Pi.

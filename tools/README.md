# Tools

Small helpers built for this project. They answer layout questions before anything is routed.

## Placement map

`placement_map/placement_map.html`, December 2026

![Placement map showing the current board](placement_map/placement_current.png)

The map opens with the parts as they sit on the KiCad board, after the part substitutions for sourcing. The core regulator, the 2.5 V and VDDA regulators and the SSD current measurement are not placed yet and therefore not shown. The earlier [rev A placement](placement_map/placement_rev_A.png) is still in the list of arrangements.

**The question:** where do the large parts go, so that the memory bus, the PCIe lanes and the power planes all get short paths?

**What it does:** shows the larger parts true to scale with their real pads and nets from the schematic. Move, rotate or flip a part and three numbers update live:

| Number | Meaning |
|---|---|
| Trace length | Sum of all signal connections as straight lines |
| Crossings | How many of those lines cross each other |
| Power path | Current times distance to the main load, summed over all rails |

**How to use it:** download the file and open it in a browser. It is a single HTML file without dependencies. Nothing is saved or sent. When a placement is good, it can be copied as a KiCad script.

**What it does not do:** it does not route, simulate or check design rules. Straight lines are an estimate, not a layout. Small resistors and capacitors are not shown.

Built together with Claude. The placement decisions are mine.

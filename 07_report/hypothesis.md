# Hypothesis

Draft of 28 December 2026, written before any hybrid simulation was run. Team to agree before step 8.

## What we found
- The battery-only EV uses the least energy (129 Wh/km) and saves 0.64 kWh from braking, but needs about 62 minutes at a 50 kW charger to refill for 400 km.
- The fuel-cell-only car refills in under 5 minutes, but saves no braking energy, uses 111.9 g of hydrogen per trip, and makes 12.5 full load changes per trip.

## Hypothesis
If we add a small battery (1.6 kWh, the size in the Toyota Mirai) and a power management system to the fuel-cell-only car, then on the same city cycle, with the same body:

1. It will use at least 20% less hydrogen than the fuel-cell-only car (89.5 g or less).
2. The fuel cell will make at most half as many full load changes (6.3 or fewer).
3. It will keep the quick hydrogen refill.

## Why we expect this
- The battery can store braking energy. The EV needed about 30% less electricity than the fuel-cell-only car for this reason, so about 30% is roughly the most braking can save. We ask for 20% because charging a battery loses some energy.
- The battery can handle the quick power jumps, so the fuel cell can run steadily. Pei et al. [12] say fewer load changes extend fuel cell life, and that fuel cell-battery hybrids can do this.

## What we do not expect
- We do not expect the hybrid to use less energy per km than the EV.
- We do not expect it to reduce wear from starting and stopping, unless it switches the fuel cell off less often.

## Rules for a fair test
- The battery must end with the same charge it started with. If it does not, we correct the hydrogen use for the difference.
- Same weight, road load, drive losses and electronics in all three cars.
- The fuel cell stays on during the trip, so all fuel cell cars have one start.
- If a prediction fails, we report it.

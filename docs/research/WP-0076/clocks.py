"""Step-gated host markers. Inherit the pinned WP-0074 diagnostic and observer lifecycle."""
import sys
from time import monotonic_ns
from audit import require
from comparison import Clock as Previous, Parity, TOOL
from series import SCHEDULE, STEPS, sites, sample


class Clock(Previous):
    def __init__(self, slot, codes, parity, ids):
        super().__init__(slot, codes, parity, ids)
        # WP-0074 only arms 'D'. Its mapping must stay empty for this schedule.
        require(not self.mapping and not self.steps, "unexpected inherited markers")
        case, arm = SCHEDULE[slot]
        self.regions = {codes[k]: tags for k, tags in sites(arm).items()}
        require(len(self.regions) == len(sites(arm)), "aliased code")
        for code, tags in self.regions.items():
            require(set(tags) <= {line for _,_,line in code.co_lines()}, "anchor")
        if self.regions:
            require(sample(case, ids) == STEPS, "hit schedule")
            self.steps = set(STEPS)
        self.active = False
        self.stats = dict(switches=[], set_region_events=0, restart_events=0, sites=0,
                          untagged=0, outside=0, choices=0, generator_other=0,
                          per_code={k:0 for k in sites(arm)})
        self.names = {codes[k]:k for k in sites(arm)}

    def __enter__(self):
        t = monotonic_ns()
        super().__enter__()
        self.stats["setup"] = [t, monotonic_ns()]
        return self

    def change(self, step, on):
        t = monotonic_ns()
        m = sys.monitoring
        for code in self.regions:
            m.set_local_events(TOOL, code, m.events.LINE if on else 0)
            self.stats["per_code"][self.names[code]] += 1
        self.active = on
        self.stats["switches"].append([step, on, t, monotonic_ns()])
        self.stats["set_region_events"] += len(self.regions)

    def line(self, code, line):
        if code is self.gen:
            if line != 1177:
                self.stats["generator_other"] += 1
                return sys.monitoring.DISABLE
            t = monotonic_ns()
            local = sys._getframe(1).f_locals
            step = local["step"]
            self.edges.append([t, local["nxt"], step])
            self.stats["choices"] += 1
            on = step in self.steps
            if on != self.active:
                self.change(step, on)
            return
        step = len(self.edges)-1
        if not self.active or step not in self.steps:
            self.stats["outside"] += 1
            raise RuntimeError("unsampled region hook")
        tag = self.regions[code].get(line)
        if tag is None:
            self.stats["untagged"] += 1
            return sys.monitoring.DISABLE
        self.marks.setdefault(str(step), []).append([monotonic_ns(), tag])
        self.stats["sites"] += 1

    def __exit__(self, *args):
        t = monotonic_ns()
        try:
            # Also clear any partially armed mapping on an exception.
            if self.active or args[0] is not None:
                for code in self.regions:
                    sys.monitoring.set_local_events(TOOL, code, 0)
        finally:
            super().__exit__(*args)
            self.stats["cleanup"] = [t, monotonic_ns()]

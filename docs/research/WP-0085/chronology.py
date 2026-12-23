"""Only input building and generation choice clocks are active during timed inference."""
import sys
from time import monotonic_ns as now
from audit import require

TOOL = 3


class Clock:
    def __init__(self,codes):
        self.mapping = {codes["gen"]:{1177},codes["prepare"]:{540,580}}
        self.choices,self.prefill = [],[]
        for code,sites in self.mapping.items():
            require(sites<={line for _,_,line in code.co_lines()},"code anchors")

    def line(self,code,n):
        if n not in self.mapping[code]:
            return sys.monitoring.DISABLE
        t = now()
        if n==1177:
            f = sys._getframe(1).f_locals
            self.choices.append([t,f["nxt"],f["step"]])
        else:
            self.prefill.append(t)

    def __enter__(self):
        m = sys.monitoring
        m.use_tool_id(TOOL,"eld-scale")
        try:
            m.register_callback(TOOL,m.events.LINE,self.line)
            for code in self.mapping:
                m.set_local_events(TOOL,code,m.events.LINE)
        except BaseException:
            self.__exit__()
            raise
        return self

    def __exit__(self,*_):
        m = sys.monitoring
        for code in self.mapping:
            m.set_local_events(TOOL,code,0)
        m.register_callback(TOOL,m.events.LINE,None)
        m.free_tool_id(TOOL)

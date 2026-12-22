"""A is the frozen WP-0071 refresh. B reduces only the newly completed range."""
from types import SimpleNamespace

from audit import require
import bench


class Full(bench.Engine):
    def __init__(self,ds):
        super().__init__(ds,"summaries")
        self.reduced = []
        self.allocations = []
        self.copied = []

    def build(self,row,scale):
        self.reduced.append(row.width)
        return super().build(row,scale)

    def work(self):
        return dict(reduced=self.reduced,allocations=self.allocations,copied=self.copied)


class Append(Full):
    """One append-only prefix on one stream. Only the first width-1 slots are complete."""
    def __init__(self,ds):
        super().__init__(ds)
        self.done = 0
        self.means = self.present = None

    def build(self,row,scale):
        k,n = row.ik,row.width
        stop = n-1
        require(k.shape[0]==1 and k.shape[2]==128 and (k.shape[1]+31)//32==n
                and stop>self.done and (self.done==0 or stop==self.done+1),
                "nonconsecutive summary update")
        if self.means is None or n>self.means.shape[0]:
            capacity = 1 << (n-1).bit_length()
            means = k.new_zeros(capacity,128)
            if self.done:
                means[:self.done].copy_(self.means[:self.done])
                self.copied.append(self.done)
            self.means = means
            # Only expose the occupied prefix. The last column exists but is always local.
            self.present = k.new_ones(capacity,dtype=bench.torch.bool)
            self.allocations.append(capacity)
        segment = SimpleNamespace(ik=k[:,32*self.done:32*stop],width=stop-self.done,router=row.router)
        completed,_ = super().build(segment,scale)
        self.means[self.done:stop].copy_(completed[0])
        self.done = stop
        return self.means[:n].unsqueeze(0),self.present[:n].unsqueeze(0)


def create(ds,mode):
    return {"full":Full,"append":Append}[mode](ds)

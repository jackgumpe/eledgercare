"""Matched, device-resident inputs. Only the projection loop is timed."""
from contextlib import contextmanager
from time import monotonic_ns as now
from types import CellType, CodeType, FunctionType
import weakref

from experiment import DEPTH, SIZE, N, CASE, SWEEPS
from audit import require, sha, publish
from attention import Attention, equal_bytes, signature


def resident(main):
    """Bind the actual WP-0093 project code with resident graphs and diagnostics off.

    Keep its visit counter and stream checks on B only. The constructor already
    did one setup launch per graph. The positive prior prevents re-acquisition.
    """
    outer = Attention.bind.__wrapped__
    code, = (c for c in outer.__code__.co_consts
             if isinstance(c, CodeType) and c.co_name == "project")
    values = dict(active=True, diag=False, add=None, calls=0, compared=0, rechecked=0,
                  self=main, slot=1, spans=[], t=main.t, prior=main.graphs[0].calls + 1)
    require(set(code.co_freevars) == set(values), "project binding drift")
    cells = {k:CellType(v) for k,v in values.items()}
    project = FunctionType(code, outer.__globals__,
                           closure=tuple(cells[k] for k in code.co_freevars))
    return project, cells["calls"]


def sweep(t, rows, project, keep, on_step=None):
    """Both arms unpack into three locals. The timed loop retains no history."""
    saved = []
    t.cuda.synchronize()
    begin = now()
    for layer, x in rows:
        if project is None:
            q = layer.q_proj(x)
            k = layer.k_proj(x)
            v = layer.v_proj(x)
        else:
            q,k,v = project(layer,x)
        if keep:
            saved.append((q,k,v))
            if on_step and len(saved) in (DEPTH,2*DEPTH):
                on_step()
        del q,k,v
    issued = now()
    t.cuda.synchronize()
    end = now()
    return [begin,issued,end], saved


def unique_storage(rows):
    # Never write pointers to a receipt.
    keys = [x.untyped_storage().data_ptr() for row in rows for x in row]
    require(len(keys) == len(set(keys)), "aliased projection storage")
    return len(keys)


def fingerprints(t, sample):
    """Hash each column in step order per layer. No tensor dumps."""
    require(len(sample)==SIZE, "input population")
    result = []
    for layer in range(DEPTH):
        columns = zip(*sample[layer::DEPTH], strict=True)
        hashes = []
        for col in columns:
            packed = t.cat(col,dim=1).contiguous().view(t.uint8)
            require(packed.shape==(1,N[CASE],2560) and
                    not t.equal(packed[:,0],packed[:,1]), "shape or stale input/output")
            hashes.append(sha(packed.cpu().numpy().tobytes()))
        require(len(hashes)==4, "sample width")
        result.append(hashes)
    return result


def verify(t, saved, sample):
    require(len(saved)==len(sample)==SIZE, "unobserved triple")
    for got, ref in zip(saved,sample,strict=True):
        equal_bytes(t,got,ref[1:])
    return len(saved)


class Collection(Attention):
    @contextmanager
    def bind(self,slot,watch):
        self.sample = []
        with super().bind(slot,watch):
            env = self.ds._dash_decode_forward.__globals__
            original = env["_main_three"]
            def save(layer,x):
                outputs = original(layer,x)
                row = (x,*outputs)
                require(all(v.shape==(1,1,1280) and v.is_cuda and v.is_contiguous()
                            and v.dtype==self.t.bfloat16 and v.device==x.device for v in row)
                        and not self.t.is_grad_enabled() and not self.t.is_autocast_enabled("cuda"),
                        "collection layout")
                copies = tuple(v.clone() for v in row)
                require(signature(copies)==signature(row), "saved layout")
                self.sample.append(copies)
                return outputs
            try:
                env["_main_three"] = save
                yield
                require(env["_main_three"] is save and len(self.sample)==SIZE, "collection coverage")
            finally:
                env["_main_three"] = original

    def counts(self):
        return [g.calls for g in self.graphs]

    def run(self, rows, arm, keep, on_step=None):
        before = self.counts()
        require(arm in ("A","B") and len(rows)==SIZE and self.study.stream==self.t.cuda.current_stream()
                and len(before)==DEPTH and len(set(before))==1, "sweep entry")
        project, visits = resident(self) if arm=="B" else (None,None)
        clock,saved = sweep(self.t,rows,project,keep,on_step)
        count = visits.cell_contents if visits is not None else 0
        delta = [y-x for x,y in zip(before,self.counts(),strict=True)]
        require(count==(SIZE if arm=="B" else 0) and delta==[count//DEPTH]*DEPTH and
                self.study.stream==self.t.cuda.current_stream(), "misrouted sweep")
        return dict(arm=arm,clock=clock,visits=len(rows),project_calls=count,delta=delta),saved

    def parity(self,rows):
        # Keep the actual returned tensors across later writes, including the
        # last return per layer. Disjoint storage catches even equal-value reuse.
        t = self.t
        passes = []
        held = []
        boundary = 0
        def after_write():
            nonlocal boundary
            # The first two outputs of every layer differ. At least one
            # overwrites the final value of B1 with a different bit pattern.
            for got,ref in zip(held[-DEPTH:],self.sample[-DEPTH:],strict=True):
                equal_bytes(t,got,ref[1:])
                boundary += 1
        for j,arm in enumerate("ABB"):
            record, outputs = self.run(rows,arm,True,after_write if j==2 else None)
            record["compared"] = verify(t,outputs,self.sample)
            passes.append(record)
            held.extend(outputs)
        static = [(g.buf,*g.out) for g in self.graphs]
        distinct = unique_storage(self.sample + static + held)
        rechecked = verify(t,held[SIZE:2*SIZE],self.sample)
        require(boundary==2*DEPTH,"publication boundary")
        return dict(passes=passes,distinct=distinct,rechecked=rechecked,boundary=boundary,finished=now())

    def local(self,record):
        t = self.t
        require(self.empty() and self.study.empty() and self.identity()==self.modules and
                self.study.reusable is not None and not t.is_grad_enabled() and
                not t.is_autocast_enabled("cuda"), "isolated entry")
        rows = tuple((self.layers[j%DEPTH],h) for j,(h,*_) in enumerate(self.sample))
        hashes = fingerprints(t,self.sample)
        snapshot = lambda: self.study.labels.sample(t)
        before = snapshot()
        runs = []
        try:
            start = now()
            spans = [self.capture(1,i,*rows[i]) for i in range(DEPTH)]
            t.cuda.synchronize()
            setup = [start,now()]
            require(self.counts()==[0]*DEPTH and self.bank==1, "main acquisition")
            side = self.study.labels.side(self.study.reusable)
            pools = [self.study.labels.pool(g.graph.pool()) for g in self.graphs]
            refs = [weakref.ref(v) for g in self.graphs for v in (g.graph,g.buf,*g.out)]
            parity = self.parity(rows)
            publish(record/"parity.json",parity)
            live = snapshot()
            for arm in SWEEPS:
                receipt,outputs = self.run(rows,arm,False)
                require(not outputs, "scored outputs retained")
                runs.append(receipt)
            timed = snapshot()
            counts = self.counts()
            require(counts==[N[CASE]*(2+SWEEPS.count("B"))]*DEPTH and
                    self.identity()==self.modules and self.study.stream==t.cuda.current_stream(),
                    "main continuity")
            final = fingerprints(t,self.sample)
            require(final==hashes, "sample changed")
            live_count = sum(ref() is not None for ref in refs)
        except BaseException:
            publish(record/"partial.json", dict(completed=runs,counts=self.counts()))
            raise
        finally:
            disposal = self.dispose()
        after = snapshot()
        retired = sum(ref() is not None for ref in refs)
        require(live_count==5*DEPTH and retired==0 and self.empty(), "main graph lifetime")
        del self.sample
        publish(record/"sweeps.json",dict(saved=len(rows),hashes=hashes,final=final,
                before=before,setup=setup,captures=spans,side=side,pools=pools,live=live,
                runs=runs,timed=timed,counts=counts,disposal=disposal,
                after=after,alive=live_count,remaining=retired))

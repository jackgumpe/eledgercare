"""Four 192-page reads. The first Stock pass binds the exact output of each new window."""
from contextlib import ExitStack, nullcontext
from importlib.util import spec_from_file_location, module_from_spec
import gc
from time import monotonic_ns as now

from protocol127 import (HERE, lengths, assemble, CASES, ORDER, counts, check, bank_check,
                         projection_check, LIMIT)
from audit import encode, sha, publish
from raw113 import source
from paired_observer import Witness
from prepare import protocol
from components import activate
from lease127 import RECORD
import torch
import banks111


def router_code(tokens):
    # Instantiate a private copy of the pinned router harness. Keep the earlier
    # prediction schedule and the live model module completely untouched.
    spec=spec_from_file_location("document_router113",HERE.parent/"WP-0091/replay.py")
    mod=module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.SCHEDULE=[(c,"P") for c in CASES]
    mod.OWNER={j:"S" for j in range(len(CASES))}
    mod.N=tokens
    mod.lifecycle=lambda j:(0,counts(j,tokens)["decode"][0],j==len(CASES)-1)
    return mod


def emit(rt,model,tokenizer,images,kwargs,watch,case,pieces,remaining):
    import inspect
    import spacing127 as spacing
    scope=inspect.unwrap(model._uocr_generate).__globals__
    old=tuple(scope[k] for k in spacing.KEYS)
    check(all(fn.__code__ in watch.targets for fn in old),"guard identity")
    tap=spacing.capture(pieces,remaining)
    with tap.install(scope):
        result=rt.run_infer_multi(model,tokenizer,images,kwargs)
    check(tuple(scope[k] for k in spacing.KEYS)==old and tap.prompt_ids==source.prompt(case),
          "guard restoration or prompt")
    return result,dict(tap.snapshot(),peak=torch.cuda.max_memory_reserved())


def window(rt, model, tokenizer, inputs, ds, native, path, ref, tokens, router, live, d, j, pieces, remaining, dense=False):
    arm=ORDER[d]
    case=CASES[j]
    stock=arm=="stock"
    check(stock==(router is None) and (arm=="all")==(live is not None),"arm")
    if live:
        check(live.counts()==counts(j,tokens),"incoming expert counts")
    watch=Witness(model)
    kwargs=protocol.build_call_kwargs(3)
    binding=[]
    torch.cuda.synchronize()
    begin=now()
    images,rasters=source.render(case)
    try:
        check(rasters==inputs[case],"fresh document raster")
        with activate(ds,watch,"A" if stock else "B",None if stock else path,
                      native,827,tokens.get(case,0),binding) as req:
            with (router.bind(j,[l.dash_router for l in watch.layers]) if router else nullcontext()):
                with (live.bind() if live else nullcontext()), watch:
                    (raw,n,_,gpu),trace=emit(rt,model,tokenizer,images,kwargs,watch,case,pieces,remaining)
    finally:
        for image in images:
            image.close()
    check((ds._dash_decode_forward,ds._block_scores_infer,ds._infer_route_select,
           ds._decode_attend)==native and binding==(["A","A"] if stock else ["B","B"])
          and (req is None if stock else (not req.engines and req.calls==tokens[case]*12)),
          "window restoration")
    stats=live.counts() if live else None
    if live:
        check(stats==counts(j+1,tokens),"outgoing expert counts")
    projection=router.projection if router else None
    projection_check(projection,arm,j,tokens)
    result,=watch.native_results
    row=dict(case=case,raw=raw,raw_sha256=sha(raw.encode()),count=n,rasters=rasters,
             prompt=protocol.PROMPT,kwargs=kwargs,parsed=source.parse(raw,rasters),
             token_ids=result["token_ids"],native_match=(raw==result["text"] and
             n==len(result["token_ids"]) and result["prompt_len"]==len(watch.prompt_ids)),
             pages=result["num_pages_out"],expected=result["expected_pages"],
             stop=result["finish_reason"],witness=watch.finish())
    label="D" if dense else str(d)
    output=publish(RECORD/f"output-{label}-{j}.json",row)
    scores=publish(RECORD/f"scores-{label}-{j}.json",trace)
    torch.cuda.synchronize()
    end=now()
    check(type(n) is int and 0<n<24000 and 0<len(raw.encode())<=protocol.MAX_RAW_OUTPUT_BYTES and
          gpu["cuda_max_reserved_bytes"]<=LIMIT,"generation limits")
    source.validate(row,case,inputs)
    check(row["stop"]=="stop" and row["count"]==len(row["token_ids"]) and row["native_match"],
          "native generation")
    if d:
        prior=ref["windows"][j]
        check(prior["case"]==case and n==tokens[case] and output==prior["output"]
              and encode(row)==(RECORD/f"output-0-{j}.json").read_bytes(),
              "document window differs from first stock")
    return (dict(case=case,start_ns=begin,end_ns=end,tokens=n,output=output),
            row["parsed"],dict(projection=projection,experts=stats,binding=binding,memory=gpu,scores=scores))


class Document:
    """One loaded-model pass, including graph construction, teardown, join and publication."""
    def __init__(self, d, model, ds, ref, pieces, remaining):
        self.pieces,self.remaining=pieces,remaining
        check((ref is None)==(d==0),"reference order")
        self.ref=ref
        self.tokens=lengths(ref)
        self.d=d
        self.arm=ORDER[d]
        self.stack=ExitStack()
        self.rows=[]
        self.pages=[]
        self.router=self.live=None
        self.original=ds._router_qk
        self.ds=ds
        self.model=model

    def __enter__(self):
        gc.collect()
        torch.cuda.synchronize()
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()
        self.start=now()
        try:
            if self.arm!="stock":
                self.router=router_code(self.tokens).Study(torch,self.ds)
            if self.arm=="all":
                self.live=self.stack.enter_context(banks111.resident_set(self.model,(1,)))
                bank_check(self.live.memory,(1,),False)
            self.capture_peak=torch.cuda.max_memory_reserved()
            check(self.capture_peak<=LIMIT,"document setup")
            return self
        except BaseException:
            self.stack.close()
            raise

    def visit(self,j,rt,tokenizer,inputs,native,path):
        check(j==len(self.rows),"window order")
        row,pages,ev=window(rt,self.model,tokenizer,inputs,self.ds,native,path,self.ref,self.tokens,
                            self.router,self.live,self.d,j,self.pieces,self.remaining)
        self.rows.append(row)
        self.pages.append(pages)
        ev.update(doc=self.d,window=row,arm=self.arm,setup_peak=self.capture_peak)
        if j==len(CASES)-1:
            check(self.router is None or self.router.empty(),"router disposal")
            self.stack.close()
            if self.live:
                bank_check(self.live.memory,(1,),True)
                ev["banks"]=self.live.memory
            joined=assemble(self.pages,[r["output"] for r in self.rows])
            digest=publish(RECORD/f"document-{self.d}.json",joined)
            torch.cuda.synchronize()
            finish=now()
            check(self.ds._router_qk is self.original and
                  (not self.d or (digest==self.ref["joined"] and
                   encode(joined)==(RECORD/"document-0.json").read_bytes())),"document seal")
            ev["document"]=dict(arm=self.arm,start_ns=self.start,end_ns=finish,
                                windows=self.rows,joined=digest)
        return ev

    def __exit__(self,*error):
        try:
            if self.router is not None and not self.router.empty():
                self.router.dispose()
        finally:
            self.stack.__exit__(*error)

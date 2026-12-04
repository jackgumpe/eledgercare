"""Finite checks on first-hit delimiter extraction with byte carry and overrun."""
from itertools import product

def first_hit(carry, tokens, end):
    data = carry
    for i in range(len(tokens) + 1):
        left, found, tail = data.partition(end)
        if found:
            return i, left, tail
        if i < len(tokens):
            data += tokens[i]
    return None

def main():
    assert first_hit(b"", [b"1", b"7|x"], b"|") == (2,b"17",b"x")
    assert first_hit(b"1", [b"7|x"], b"|") == (1,b"17",b"x")
    assert first_hit(b"17|x", [], b"|") == (0,b"17",b"x")
    assert first_hit(b"1", [b"7<", b"/t", b"d>n"], b"</td>") == (3,b"17",b"n")
    assert first_hit(b"x", [b"aa", b"a"], b"aa") == (1,b"x",b"")
    cases = 0
    for carry, end in product([b"",b"a",b"17",b"17|n"],[b"|",b"aa"]):
        for n in range(4):
            for tokens in product([b"a",b"|x",b"7|x",b"1",b"aa"],repeat=n):
                result=first_hit(carry,tokens,end)
                left, found, all_tail=(carry+b"".join(tokens)).partition(end)
                if found:
                    k,value,tail=result
                    assert value==left and tail+b"".join(tokens[k:])==all_tail
                    assert k==0 or end not in carry+b"".join(tokens[:k-1])
                else:
                    assert result is None
                cases+=1
    print(f"5 explicit boundary controls and {cases} exhaustive scans passed")
if __name__=="__main__":
    main()

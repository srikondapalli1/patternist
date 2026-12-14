import textwrap


def P(id, title, lc, diff, hook, body, sig, ins, tc, sc, sol, tests,
      fn=None, args="", ret="", trap=None, argk=None, retk=None, cmp=None,
      design=False, starter=None):
    """One problem.

    hook  : one-line 'reel caption' version of the problem (no technique names)
    body  : the full problem, in our own words
    sig   : the cues in the problem that point at the pattern
    ins   : the key insight, one or two sentences
    trap  : (pattern_id, why that tempting pattern doesn't fit)
    tests : [(args_list, expected)] or, for design problems, [(ops, args, expected)]
    """
    assert diff in ("E", "M", "H"), id
    if design:
        tests = [dict(ops=o, args=a, out=e) for (o, a, e) in tests]
    else:
        tests = [dict(**{"in": list(a)}, out=e) for (a, e) in tests]
    return dict(
        id=id, title=title, lc=lc, diff=diff, hook=hook,
        body=textwrap.dedent(body).strip(), sig=sig, ins=ins,
        tc=tc, sc=sc, sol=textwrap.dedent(sol).strip("\n"), tests=tests,
        fn=fn, args=args, ret=ret, trap=list(trap) if trap else None,
        argk=argk, retk=retk, cmp=cmp, design=design, starter=starter,
    )

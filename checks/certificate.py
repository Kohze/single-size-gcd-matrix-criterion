"""Interval and integer certificate for the prescribed matrix, s=B=2, N=2^112.
Arb certifies each enclosure. SciPy supplies guesses only. The positive integer
vector may be regenerated with --make-vector or read from the bundled evidence.
"""
from pathlib import Path
import math, json, os, sys
from flint import arb, ctx
from scipy.optimize import brentq
if not __debug__: raise SystemExit("Enable assertions.")
ctx.prec=144
D=Path(__file__).resolve().parents[1]/'evidence'
L=112*arb(2).log()
def entropy(x):
    v=(-2*x).exp()
    return (1+v).log()+2*x*v/(1+v)

def smooth(M=8192):
    # For T=487 use x_j=12j/M and t_j=T sqrt(sinh(x_j)/x_j).
    T=arb(487)
    a=T
    H=arb(2).log()
    upper=H*(T.log().ei()-arb(2).log().ei())
    loss=arb(0)
    for j in range(1,M+1):
        x=arb(12*j)/M
        b=T*(x.sinh()/x).sqrt()
        assert a<b
        upper+=H*(b-a)/a.log()
        loss+=(1-1/x.cosh())*(1/a-1/b)/a.log()
        a=b
        H=entropy(x)
    upper+=4*T**4/(3*a**3*a.log())
    loss+=1/(a*a.log())
    lower=15/arb.pi()**2*(-loss).exp()
    print('L0(487) upper',upper,'L',L,'benchmark lower',lower)
    assert upper<L
    assert lower>arb(1519467)/1000000
    return upper,lower

def first_primes(d):
    res=[]
    i=2
    while len(res)<d:
        if all(i%j for j in range(2,math.isqrt(i)+1)):
            res.append(i)
        i+=1
    return res

def roots(primes,Z):
    X=[]
    for p in primes:
        if p<Z:
            X.append(arb(0))
            continue
        assert p>Z
        # The float is never trusted. Both sides are compared with Arb below.
        q=(float(Z)/p)**2
        y=brentq(lambda t:t/math.sinh(t)-q,1.e-10,100.,xtol=1.e-14)
        k=round(y*10**12)
        lo=arb(k-10)/10**12
        hi=arb(k+10)/10**12
        value=(Z/p)**2
        assert 0<lo and lo>value*lo.sinh() and hi<value*hi.sinh()
        X.append(lo.union(hi))
    return X,sum(map(entropy,X),arb(0))

def support(primes):
    x0,h0=roots(primes,arb(528877777)/10**6)
    x1,h1=roots(primes,arb(528877778)/10**6)
    print('entropy bracket',h0,h1)
    assert h0<L<h1
    r=99
    assert primes[r-1]<528 and primes[r]>529
    z=[a.union(b) for a,b in zip(x0,x1)]
    I=sum(((1+(-2*x).exp()).log() for x in z),arb(0))
    assert I<L
    S=[(1,I)]
    stopped=False
    for p,x in zip(primes[r:],z[r:]):
        if I+2*x>L:
            # The root is increasing with p and I is the minimum information.
            stopped=True
            break
        new=[]
        for a,t in S:
            u=t+2*x
            if u<L:
                new.append((a*p,u))
            else:
                assert u>L, (p,a,u,L)
        S.extend(new)
    assert stopped
    vals=sorted(a for a,t in S)
    print('uniform factors',r,'reduced dimension',len(vals))
    assert len(vals)==len(set(vals))==736
    return vals,primes[:r]

def generate(vals):
    os.environ['OPENBLAS_NUM_THREADS']='1'
    import numpy as np
    K=np.array([[(math.gcd(a,b)**2/(a*b))**2 for a in vals] for b in vals])
    _,V=np.linalg.eigh(K)
    w=[max(1,round(abs(float(x))*10**19)) for x in V[:,-1]]
    (D/'positive.json').write_text(json.dumps(w)+'\n',encoding='utf-8')

def integer_proof(vals,uniform):
    w=json.loads((D/'positive.json').read_text('utf-8'))
    assert len(w)==len(vals) and all(type(t) is int and t>0 for t in w)
    num=math.prod(t*t+1 for t in uniform)
    den=math.prod(t*t for t in uniform)
    unit=10**30
    mx=0
    for a,v in zip(vals,w):
        dot=0
        for b,u in zip(vals,w):
            k=(a*b)**2
            dot+=u*((unit*math.gcd(a,b)**4+k-1)//k)
        # Compare upper-rounded (K w)_a / w_a times the uniform product.
        assert dot*num*10**7 < 15194665*den*unit*v
        mx=max(mx,(dot*num*10**12+den*unit*v-1)//(den*unit*v))
    print("certified upper, in units of 10^-12",mx)
    return mx

upper,lower=smooth()
vals,uniform=support(first_primes(112**2+1))
if '--make-vector' in sys.argv:generate(vals)
mx=integer_proof(vals,uniform)
out=dict(log2N=112,s=2,d=12545,uniform=len(uniform),reduced=len(vals),mesh=8192,
         lower_T=487,lower_Z_times_1e6=528877777,upper_Z_times_1e6=528877778,
         upper_lambda_times_1e12=mx,lower_benchmark_times_1e6=1519467)
assert mx<1519466500000<1519467000000
(D/'certificate.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print("Certified strict reversal at N=2^112 for the prescribed matrix.")

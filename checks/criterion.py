"""Finite downset search and two normalizations of the s = 2 benchmark."""
from pathlib import Path
import math, json, itertools
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import expi, exp1
import mpmath as mp
if not __debug__: raise SystemExit("Enable assertions.")
log=math.log
def downsets(d,n):
    # All order ideals reached by adjoining a point above all immediate predecessors.
    level={(0,)}
    for k in range(1,n):
        new=set()
        for S in level:
            for x in range(1,1<<d):
                if x in S: continue
                if all((x^(1<<i)) in S for i in range(d) if (x >> i) & 1):
                    new.add(tuple(sorted(S+(x,))))
        level=new
    return sorted(level)
def compute(n):
    d=n-1
    primes=(2,3,5,7,11,13,17)[:d]
    prod=np.array([math.prod(p for i,p in enumerate(primes) if (x >> i) & 1) for x in range(1<<d)])
    a=np.float64(prod)**-2
    def top(S):
        return float(np.linalg.eigvalsh(a[np.bitwise_xor.outer(S,S)])[-1])
    subsets=downsets(d,n)
    lam,S=max((top(S),S) for S in subsets)
    if n<=5:
        full=max(top(S) for S in itertools.combinations(range(1<<d),n))
        assert abs(full-lam)<1e-12
    T=brentq(lambda T:entropy(T)-log(n),.1,100,xtol=1.e-13)
    # First method uses the missing tail. The second uses the Fenchel transform.
    lo=max(T,2.)
    rest=exp1(log(lo))-integral(lambda z:local(T,lo,z)[1]/(lo*math.exp(z)* (log(lo)+z)))
    B=log(15/math.pi**2)-rest
    dual=0.
    if T>2:
        dual=exp1(log(2))-exp1(log(T))-log(2)*(expi(log(T))-expi(log(2)))/T**2
    def integrand(z):
        H,a=local(T,lo,z)
        t=lo*math.exp(z)
        return (a/t-H*t/T**2)/log(t)
    dual+=integral(integrand)+log(n)/T**2
    err=dual+log(15/math.pi**2)+expi(-log(2))-B
    assert abs(err)<1.e-11 and abs(entropy(T)-log(n))<1.e-10
    return dict(N=n,downsets=len(subsets),support=sorted(map(int,prod[list(S)])),
                eigenvalue=lam,T=T,benchmark=math.exp(B),log_ratio=log(lam)-B,dual_error=err)
def local(T,lo,z):
    v=(T/lo)**2*math.exp(-2*z)
    if v>=1: return (log(2),1.)
    x=brentq(lambda x:x/math.sinh(x)-v,1.e-10,120.,xtol=1.e-14)
    return math.log1p(math.exp(-2*x))+2*x/(1+math.exp(2*x)),1/math.cosh(x)
def integral(f):
    return quad(f,0,25,epsabs=2.e-12,epsrel=2.e-12,limit=250)[0]
def entropy(T):
    lo=max(T,2.)
    return log(2)*(expi(log(lo))-expi(log(2)))+integral(
        lambda z:local(T,lo,z)[0]*lo*math.exp(z)/(log(lo)+z))
def J2(z):
    def integrand(x):
        return (x/math.sinh(x))**(1-z/2)*math.tanh(x)/math.cosh(x)
    a=integral(lambda x:integrand(x).real)+1j*integral(lambda x:integrand(x).imag)
    return 2*a/z/(2-z)
mp.mp.dps=50
def B(s):
    return mp.log(abs(mp.zeta(s)))-mp.log(mp.zeta(2*s))+mp.ei((1-s)*mp.log(2))
center=mp.euler+mp.log(mp.log(2))-mp.log(mp.zeta(2))
for side in [-1,1]: assert abs(B(1+side*mp.mpf('1e-26'))-center)<mp.mpf('1e-24')
C=float(2+mp.euler-mp.log(4*mp.pi))
b=J2(.5).real/2
first=J2(.5+14.134725141734695j)
assert 0<b and C<.0462 and C*21.5<1 and 2*abs(first)<1.5*C*b
rows=[compute(n) for n in range(2,9)]

def fixed(n):
    def primerange(a,b):
        return (i for i in range(a,b) if all(i%t for t in range(2,math.isqrt(i)+1)))
    L=log(n)
    d=1+math.ceil(math.log2(n)**2)
    from itertools import islice
    primes=list(islice(primerange(2,1000000),d))
    assert len(primes)==d
    def information(Z):
        return sum(local(Z,max(Z,p),0.)[0] for p in primes)
    Z=brentq(lambda Z:information(Z)-L,.01,float(primes[-1]),xtol=1.e-14)
    ell=np.array([0 if Z>=p else 2*brentq(lambda x:x/math.sinh(x)-(Z/p)**2,1.e-10,120.) for p in primes])
    I0=sum(np.log1p(np.exp(-ell)))
    S=[(1,I0)]
    z=sum(l==0 for l in ell)
    uniform=math.prod(1+p**-2 for p in primes[:z])
    for p,l in zip(primes[z:],ell[z:]):
        if l+I0>L: break
        S+=[(p*m,I+l) for m,I in S if I+l<=L]
    w=L**.375
    vals=[m for m,I in S]
    f=np.array([math.exp(-I/2)*max(0.,1-abs(I-L+w)/w) for _,I in S])
    assert len(vals)<3000, (n,len(vals))
    K=uniform*np.array([[(math.gcd(m,k)**2/(m*k))**2 for m in vals] for k in vals])
    lam=float(np.linalg.eigvalsh(K)[-1])
    R=float(f@K@f/(f@f)) if f@f>0 else 1.
    assert 0<len(S)*2**int(z)<=n and 1-1.e-10<=R<=lam+1.e-10
    assert abs(information(Z)-L)<1.e-10
    T=brentq(lambda T:entropy(T)-L,.1,5000.)
    lo=max(T,2.)
    rest=exp1(log(lo))-integral(lambda x:local(T,lo,x)[1]/(lo*math.exp(x)*(log(lo)+x)))
    target=15/math.pi**2*math.exp(-rest)
    return dict(N=n,d=d,Z=Z,uniform=int(z),compressed=len(S),count=len(S)*2**int(z),lam=lam,rayleigh=R,
                benchmark=target,scaled_gap=log(R/target)*T**1.5*log(T))
fixed_rows=[fixed(n) for n in list(range(2,9))+[16,64,256,1024,4096,2**16,2**24,2**32,2**40,2**56,2**80,2**112]]
for row in rows:
    assert fixed_rows[row['N']-2]['lam']<=row['eigenvalue']+1.e-10
out=dict(cases=rows,fixed=fixed_rows,B1=float(center),b2=b,J2_first=[first.real,first.imag],
         zero_constant=C,relative_bound_at_2=C*1.5,relative_bound_at_22=C*21.5)
print(json.dumps(out,indent=2))
(Path(__file__).resolve().parents[1]/'evidence'/'criterion.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')

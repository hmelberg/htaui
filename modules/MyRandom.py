import anvil.server
import anvil.facebook.auth
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.users
# This is a module.
# You can define variables and functions here, and use them from any form. For example:
#
#    import Module2
#
#    Module2.say_hello()
#
from math import log as _log, exp as _exp, pi as _pi, e as _e
#from math import sqrt as _sqrt, acos as _acos, cos as _cos, sin as _sin
from math import sqrt as _sqrt

from random import random

## Adapted code from CPyton original (3.8)
# works, but there may be a problem with this approach if we want to use seed?

# NV_MAGICCONST = 4 * _exp(-0.5)/_sqrt(2.0)
# TWOPI = 2.0*_pi
LOG4 = _log(4.0)
SG_MAGICCONST = 1.0 + _log(4.5)
# BPF = 53        # Number of bits in a float
# RECIP_BPF = 2**-BPF

def gammavariate(alpha, beta):
        """Gamma distribution.  Not the gamma function!
        Conditions on the parameters are alpha > 0 and beta > 0.
        The probability distribution function is:
                    x ** (alpha - 1) * math.exp(-x / beta)
          pdf(x) =  --------------------------------------
                      math.gamma(alpha) * beta ** alpha
        """

        # alpha > 0, beta > 0, mean is alpha*beta, variance is alpha*beta**2

        # Warning: a few older sources define the gamma distribution in terms
        # of alpha > -1.0
        if alpha <= 0.0 or beta <= 0.0:
            raise ValueError('gammavariate: alpha and beta must be > 0.0')

        
        if alpha > 1.0:

            # Uses R.C.H. Cheng, "The generation of Gamma
            # variables with non-integral shape parameters",
            # Applied Statistics, (1977), 26, No. 1, p71-74

            ainv = _sqrt(2.0 * alpha - 1.0)
            bbb = alpha - LOG4
            ccc = alpha + ainv

            while 1:
                u1 = random()
                if not 1e-7 < u1 < .9999999:
                    continue
                u2 = 1.0 - random()
                v = _log(u1/(1.0-u1))/ainv
                x = alpha*_exp(v)
                z = u1*u1*u2
                r = bbb+ccc*v-x
                if r + SG_MAGICCONST - 4.5*z >= 0.0 or r >= _log(z):
                    return x * beta

        elif alpha == 1.0:
            # expovariate(1/beta)
            return -_log(1.0 - random()) * beta

        else:   # alpha is between 0 and 1 (exclusive)

            # Uses ALGORITHM GS of Statistical Computing - Kennedy & Gentle

            while 1:
                u = random()
                b = (_e + alpha)/_e
                p = b*u
                if p <= 1.0:
                    x = p ** (1.0/alpha)
                else:
                    x = -_log((b-p)/alpha)
                u1 = random()
                if p > 1.0:
                    if u1 <= x ** (alpha - 1.0):
                        break
                elif u1 <= _exp(-x):
                    break
            return x * beta

          
def betavariate(self, alpha, beta):
    """Beta distribution.
    Conditions on the parameters are alpha > 0 and beta > 0.
    Returned values range between 0 and 1.
    """

    # This version due to Janne Sinkkonen, and matches all the std
    # texts (e.g., Knuth Vol 2 Ed 3 pg 134 "the beta distribution").
    y = gammavariate(alpha, 1.0)
    if y == 0:
        return 0.0
    else:
        return y / (y + self.gammavariate(beta, 1.0))

## -------------------- Pareto --------------------

def paretovariate(alpha):
    """Pareto distribution.  alpha is the shape parameter."""
    # Jain, pg. 495

    u = 1.0 - random()
    return 1.0 / u ** (1.0/alpha)

## -------------------- Weibull --------------------

def weibullvariate(alpha, beta):
    """Weibull distribution.
    alpha is the scale parameter and beta is the shape parameter.
    """
    # Jain, pg. 499; bug fix courtesy Bill Arms

    u = 1.0 - random()
    return alpha * (-_log(u)) ** (1.0/beta)

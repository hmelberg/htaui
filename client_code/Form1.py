from ._anvil_designer import Form1Template
from anvil import *
import anvil.server
import anvil.facebook.auth
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.users

import random
import math
#import numpy.random as ranp
import MyRandom
#import decimal

 


class Form1(Form1Template):

  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)

    # Any code you write here will run when the form opens.

    
  def button_1_click(self, **event_args):
    """This method is called when the button is clicked"""
    
    print(dir(random))
    x=MyRandom.gammavariate(7.5,1)
    #x=getattr(random, 'gamma')(2,3)
    z=self.call_js('eval_expr','8+2')
    a=decimal.Decimal('5.25')
    b =decimal.Decimal('9.3')
    print(a*b)
    print(x)
    print(z)
    
    
#   def button_1_click(self, **event_args):
#     """This method is called when the button is clicked"""
#     x=getattr(random, 'betavariate')(5,2)
#     print(x)
#     pass

# random.randint(a, b)¶
# Return a random integer N such that a <= N <= b.

# Functions for sequences:

# random.choice(seq)
# Return a random element from the non-empty sequence seq. If seq is empty, raises IndexError.

# random.shuffle(x[, random])
# Shuffle the sequence x in place. The optional argument random is a 0-argument function returning a random float in [0.0, 1.0); by default, this is the function random().

# Note that for even rather small len(x), the total number of permutations of x is larger than the period of most random number generators; this implies that most permutations of a long sequence can never be generated.

# random.sample(population, k)
# Return a k length list of unique elements chosen from the population sequence. Used for random sampling without replacement.

# New in version 2.3.

# Returns a new list containing elements from the population while leaving the original population unchanged. The resulting list is in selection order so that all sub-slices will also be valid random samples. This allows raffle winners (the sample) to be partitioned into grand prize and second place winners (the subslices).

# Members of the population need not be hashable or unique. If the population contains repeats, then each occurrence is a possible selection in the sample.

# To choose a sample from a range of integers, use an xrange() object as an argument. This is especially fast and space efficient for sampling from a large population: sample(xrange(10000000), 60).

# The following functions generate specific real-valued distributions. Function parameters are named after the corresponding variables in the distribution’s equation, as used in common mathematical practice; most of these equations can be found in any statistics text.

# random.random()
# Return the next random floating point number in the range [0.0, 1.0).

# random.uniform(a, b)
# Return a random floating point number N such that a <= N <= b for a <= b and b <= N <= a for b < a.

# The end-point value b may or may not be included in the range depending on floating-point rounding in the equation a + (b-a) * random().

# random.triangular(low, high, mode)
# Return a random floating point number N such that low <= N <= high and with the specified mode between those bounds. The low and high bounds default to zero and one. The mode argument defaults to the midpoint between the bounds, giving a symmetric distribution.

# New in version 2.6.

# random.betavariate(alpha, beta)
# Beta distribution. Conditions on the parameters are alpha > 0 and beta > 0. Returned values range between 0 and 1.

# random.expovariate(lambd)
# Exponential distribution. lambd is 1.0 divided by the desired mean. It should be nonzero. (The parameter would be called “lambda”, but that is a reserved word in Python.) Returned values range from 0 to positive infinity if lambd is positive, and from negative infinity to 0 if lambd is negative.

# random.gammavariate(alpha, beta)
# Gamma distribution. (Not the gamma function!) Conditions on the parameters are alpha > 0 and beta > 0.
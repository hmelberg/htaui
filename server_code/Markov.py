import anvil.facebook.auth
import anvil.google.auth, anvil.google.drive, anvil.google.mail
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.users
import anvil.server


from asteval import Interpreter



@anvil.server.callable
def aexprs2num(expr, defaults):
  """
  Evaluates text expressions and creates numbers when possible
  """
  num=defaultdict(dict)    
  aeval=Interpreter()     
  
  to_beta="""def to_beta(mean,sd):
  a=((mean**2 * (1-mean)) / sd**2) - mean
  b= a*((1-mean)/mean)
  return random.beta(a,b)"""

  to_gamma="""def to_gamma(mean,sd):
      a=mean**2/sd**2
      b=sd**2/mean
      return random.gamma(a,b)"""
  aeval(to_beta)
  aeval(to_gamma)
  aeval(defaults)
  nums = [aeval(expr) for expr in exprs]
  return nums

@anvil.server.callable
def aexpr2num(expr, defaults):
  """
  Evaluates text expressions and creates numbers when possible
  """
  num=defaultdict(dict)    
  aeval=Interpreter()     
  
  to_beta="""def to_beta(mean,sd):
  a=((mean**2 * (1-mean)) / sd**2) - mean
  b= a*((1-mean)/mean)
  return random.beta(a,b)"""

  to_gamma="""def to_gamma(mean,sd):
      a=mean**2/sd**2
      b=sd**2/mean
      return random.gamma(a,b)"""
  aeval(to_beta)
  aeval(to_gamma)
  aeval(defaults)
  num = aeval(expr)
  return num
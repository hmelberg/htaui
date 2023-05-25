import anvil.facebook.auth
import anvil.google.auth, anvil.google.drive, anvil.google.mail
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.users
import anvil.server

# This is a server module. It runs on the Anvil server,
# rather than in the user's browser.
#
# To allow anvil.server.call() to call functions here, we mark
# them with @anvil.server.callable.
# Here is an example - you can replace it with your own:
#
# @anvil.server.callable
# def say_hello(name):
#   print("Hello, " + name + "!")
#   return 42
#

# from asteval import Interpreter


# @anvil.server.callable
# def evaluate_data(data, node=None, attr=None):
#   """
#   Evaluates text expressions and creates numbers when possible
#   """
#   num=defaultdict(dict)    
#   aeval=Interpreter()     
#   aeval(to_beta)
#   aeval(to_gamma)
#   #data[taxi][default] = 500
#   #data[node][attr] = 500

  
#   to_beta="""def to_beta(mean,sd):
#   a=((mean**2 * (1-mean)) / sd**2) - mean
#   b= a*((1-mean)/mean)
#   return random.beta(a,b)"""

#   to_gamma="""def to_gamma(mean,sd):
#       a=mean**2/sd**2
#       b=sd**2/mean
#       return random.gamma(a,b)"""

#   num['default']={}
#   if ('default' in data) and (not node) and (not attr):
#       for attr, expr in data['default'].items():
#           #print('default evals', attr, expr)
#           aeval(f"{attr}={expr}")
#           #num['default'][attr]=aeval.symtable[attr]
#           # what if a default expr has a reference that has not yet been calculated?

  
#   attrset=set()
# #better to have a separate function for isolated node or attr updates?
# #    if node:
# #        data={nod:data for nod, data in data.items() if nod==node}
# #    if attr:
# #        new_data=defaultdict(dict)
# #        for nod, data in data.items():
# #            for attr, expr in data.items():
# #                if attr in data:
# #                    new_data[node][attr]=expr
# #        data=new_data
        
                    
#     for node, attrs in data.items():
#         if node != 'default':
#             num[node]={}
            
#             for attr, expr in attrs.items():
#                 try:
#                     if expr == '(rest)':
#                         pass
#                     else:
#                         if attr not in attrset:
#                             aeval(f"{attr}=dict()")
#                             attrset.add(attr)
#                         #print('aeval', attr, node, expr)
#                         aeval(f"{attr}['{node}']={expr}")
#                         num[node][attr]=aeval.symtable[attr][node]
#                 except:
#                     #print('bad exception', node, attr, expr)
#                     pass
  
#     for node, attrs in data.items():     
#         for attr, expr in attrs.items():
#             if expr=='(rest)':
#                 decendants =  [nod for nod in data.keys() if nod.rsplit('.',1)[0] == node.rsplit('.',1)[0]]
#                 siblings = [nod for nod in decendants if nod.count('.')==node.count('.')]
#                 siblings.remove(node)
#                 values = [num[nod][attr] for nod in siblings]
#                 num[node][attr] = 1-sum(values)
                    

#                     # a text variable that cannot be made numeric
#                     # print('error',expr)
    
#     # do a second sweep to catch references to nodes not calculated?
#     # handle "rest" issues
#     # problem with circularity (references to references to references .. may end up never being calculated?)
#     # problem with second sweep and keeping old variables (for some) until they are recalculatd, so new is based on old, while new new is draws again, so the relationship is invalidated?
#     return num
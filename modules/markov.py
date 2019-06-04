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
#    import Module1
#
#    Module1.say_hello()
#

def multiply_list(a_list) : 
    result = 1
    for x in a_list: 
         result = result * x  
    return result
  
def vector_matrix_mul(v, m):
  x=0
  for n, row in range(len(m)):
    row = zip(v, m[:x])
    cell = sum([n[0]*n[1]for n in row])
    new_vector.append(cell)
    x=x+1
    
def matrix(tmatrix, states, edges):
  for from_state in states:
    for to_state in states:
      edge=from_state+','+to_state
      if not edge in edges:
        tmatrix[from_state][to_state]=0
  return tmatrix
      

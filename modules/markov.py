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
  new_vector=[]
  v_length = len(v)
  m_length = len(m)
  
  for n in range(int((m_length/v_length))):
    column = m[n::v_length]
    row = zip(v, column)
    cell = sum([n[0]*n[1]for n in row])
    new_vector.append(cell)
  return new_vector
    
def fix_matrix(matrix, states, edges):
  for from_state in states:
    for to_state in states:
      edge=from_state+','+to_state
      if not edge in edges:
        matrix[from_state][to_state]=0
  return matrix

def valid_tmatrix(tmatrix):
  for state, to_states in tmatrix.items():
    p_sum = sum(to_states.values())
    if p_sum!=1:
      print('Invalid transition matrix, prob from state does not sum to 1', state, p_sum)
      
  

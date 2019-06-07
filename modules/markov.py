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
  
def vector_matrix_mul(v, m, sum_to_one=True):
  new_vector=[]
  v_length = len(v)
  m_length = len(m)
  sum_v = sum(v)
  v = [x/sum_v for x in v]
  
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

def valid_tmatrix(tmatrix, sum_to_one=False):
  for from_state, to_states in tmatrix.items():
    p_sum = sum(to_states.values())
    if round(p_sum, 1)!=1.0:
      print('Invalid transition matrix, prob from state does not sum to 1', state, p_sum)
      if sum_to_one:
        n = len(to_states)
        for to_state, value in to_states.items():
          tmatrix[from_state][to_state] = tmatrix[from_state][to_state]/p_sum
  return tmatrix

def fix_rest(matrix):
  # matrix is always square, so ok
  nstates=int(len(matrix)**0.5)
  for pos in range(0,len(matrix), nstates): 
    row=matrix[pos : pos+nstates]
    if -1 in row:
      row_sum=sum(row)+1
      new_num = 1-row_sum
      new_row = [num if num>-0.1 else new_num for num in row]
      matrix[pos : pos+nstates]=new_row
  return matrix

  

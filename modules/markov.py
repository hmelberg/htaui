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
import decision

# def prob2expr(dikt, attr='p', nodes=None, stringify=False):
#   expr = [get(node, 'p', 0) for node in nodes for node in nodes]:
#   if stringify:
    
#   node, edge, node_data, edge_data, graph_data = markov.unpack_model(model)
#   states=list(node.keys())
       
#     for node, attrs in self.node_data.items():
#         for name, expr in attrs.items():
#           self.node_data_num[node][name] = decision.text2num(expr, defaults=defaults)
    
#     for edge, attrs in self.edge_data.items():
#         for name, expr in attrs.items():
#           self.edge_data_num[edge][name] = decision.text2num(expr, defaults=defaults)
    

#     ematrix = defaultdict(dict)
#     tmatrix = defaultdict(dict)
#     column = defaultdict(dict)
    
#     for edge in self.edge.keys():
#       from_state, to_state = edge.split(',')
#       p=self.edge_data_num[edge]['p']
#       e=self.edge_data[edge]['p'] 
#       tmatrix[from_state][to_state]=p
#       ematrix[from_state][to_state]=e
#       #column[to_state][from_state]=p

# #     tmatrix=markov.fix_matrix(matrix=tmatrix, 
# #                                states=self.node.keys(), 
# #                                edges=self.edge.keys())
    
#     ematrix=markov.fix_matrix(matrix=ematrix, 
#                                states=self.node.keys(), 
#                                edges=self.edge.keys())
     
#     #do probabilities sum to one
# #     for state in states:
# #       print(tmatrix[state].values())
      
# #     tmatrix = markov.valid_tmatrix(tmatrix, sum_to_one=True)
    
    
#     #print(tmatrix)
#     zeros = [0]*(len(states)-1)
#     start_distribution = [1]
#     start_distribution.extend(zeros)
    
#     t2matrix=[]
#     e2matrix=[]
#     for state in states:
# #       t2matrix.extend(tmatrix[state].values())
#       e2matrix.extend(ematrix[state].values())
    
    
#     print(t2matrix)
#     e2string = [str(trans_p) for trans_p in e2matrix]

def dict2num(dikt):
  new_dict={}
  for name, expr in dikt.items():
    new_dict[name] = decision.text2num(expr)
  return new_dict
      

def get_shares(states, start_vector, expr, defaults, steps=300):
  dist={}
  current_dist=start_vector
  dist[0]=start_vector
    
  defaults['rest'] = -1
  for t in range(1, 1000):
    defaults['step'] = t
    t2matrix = call_js('math.eval', expr, defaults)
    t2matrix=fix_rest(t2matrix) 
    #print(t2matrix)
    dist[t] = markov.vector_matrix_mul(v=dist[t-1], m=t2matrix)
    #dist2.extend(markov.vector_matrix_mul(v=dist[t-1], m=t2matrix))
    
    # format it so we have share of population in each state
    # refactor! can be a done a lot more efficiently (above and below)
  share={}
  share_name={}
  all_traces=[]
    
  for state_num, state in enumerate(states):
    share[state]=[]
    for t in range(len(dist)):
      share[state].append(dist[t][state_num])
        
  return share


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

  

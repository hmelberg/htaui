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
import re

from anvil import get_open_form



# def aeval_exprs(exprs):
#   for expr in exprs:
#     try:
#       float(expr)
#       content = expr
#     except:
#       if '(' not in expr:
#         content = expr
#       text,args=expr.split('(',1)
#       if text in distributions:
#   return new_exprs
     
  
    
def _one_generation(self, p_exprs, defaults, nodes):
    states=nodes
    start_distribution = [1 if node==nodes[0] else 0 for node in nodes]
    current_dist=start_distribution
    dists=start_distribution
    
    for t in range(1, 200):
        defaults['step'] = t
        # ok, since all distrbutions draws have been made, all it does is to handle compounds, like "time in model"?
        t2matrix = get_open_form().call_js('math.eval', p_exprs, defaults)
        
        t2matrix=markov.fix_rest(t2matrix) 
        new_dist = markov.vector_matrix_mul(v=current_dist, m=t2matrix)
        dists.extend(new_dist)
        current_dist=new_dist    
          
    cost_exprs = [self.node_data[node]['c'] for node in states]
    cost_exprs = markov.insert_distribution_nums(cost_exprs)
    cost_nums = self.call_js('math.eval',cost_exprs , defaults)

    benefit_exprs = [self.node_data[node]['b'] for node in states]
    benefit_exprs = markov.insert_distribution_nums(benefit_exprs)
    benefit_nums = self.call_js('math.eval',benefit_exprs , defaults)

    share={}
    cost={}
    benefit={}
    
    for state_num, state in enumerate(states):
      share[state]=dists[state_num::len(states)]
      cost[state] = sum(share[state])*cost_nums[state_num]
      benefit[state] = sum(share[state])*benefit_nums[state_num]
    
    total_cost = sum([costs for costs in cost.values()])
    total_benefit = sum([benefits for benefits in benefit.values()])
    
    params={'p': p}
    return total_cost, total_benefit
  
def _npsa(self, model, n=100, plot=True): #todo:factor out, no need for self here
    node=model['nodes']
    edge=model['edges']
    node_data=model['node_data']
    edge_data=model['edge_data']
    graph_data=model['graph_data']
    
    states=list(node.keys())
    nodes=states
    
    sim_cost=[]
    sim_benefit=[]
    
    # create transition matrix expression (as a vector)
    p_exprs = markov.make_prob_expr(nodes=nodes, 
                                    edge_data=edge_data, 
                                    p='p')

    for n  in range(100):
      defaults=markov.dict2num(graph_data['model_attrs'])
      #todo: change the dict2num so defaults can be compund expressions
      
      defaults['rest'] = -1
      
      p_exprs=markov.insert_distribution_nums(p_exprs)
    
      total_cost, total_benefit, params =self._one_generation(p_exprs=p_exprs, 
                                                     defaults=defaults,
                                                     nodes=states)
      
      sim_cost.append(total_cost)
      sim_benefit.append(total_benefit)
      param.append(params)
      
    return sim_cost, sim_benefit


def insert_distribution_nums(exprs):
  distributions=['beta','gamma','normal', 'triangular', 'uniform', 'exponential', 
               'lognormal', 'logseries', 'multinomial', 'pareto','weibull']
  new_exprs=[]
  for expr in exprs:

    content=expr
    if '(' in expr:      
      text, args = expr.split('(')
      #todo:should also check if compound
      #here: check if default is inside a distribution call, in which case a server call is needed
      if text in distributions:
        args=args.strip(')').split(',')
        try:
          a= [float(arg) for arg in args]

          content = str(decision.text2num(expr))

          # xxould check is the return is numeric, if not, probably compount so another server call
          # avoid compound problem?
        except:
          #todo
          #alos: only for paid accounts
          content=anvil.server.call('text2num', expr)
    new_exprs.append(content)
  return new_exprs

def is_compound(expr):
    dividers = '+ - * /'.split()
    compound=any([divider in expr for divider in dividers])
    return compound

def make_prob_expr(nodes, edge_data, p='p', defaults=None, sum_to_one=True):
  p_exprs=[]
  for from_node in nodes:
    for to_node in nodes:
      edge=from_node+','+to_node
      if (from_node==to_node) and ('p' not in edge_data[edge]) and (sum_to_one==True):
        expr='rest'
      else:
        expr = edge_data[edge].get('p', 0)
      p_exprs.append(str(expr))
      
#   #make it all numeric and avoid 'rest' if all other exprs are numeric
#   if all([((expr.replace('.','').isdigit()) or (expr=='rest')) for expr in p_exprs]):
#     length=len(expr)
#     row_length=int(length**0.5)
#     for i, row in enumerate(range(0, length,row_length)):
#       row_exprs = expr[i:(row_length*i)+row_length]
#       row_sum=sum([float(expr) if expr!='rest' else 0 for expr in row_exprs])
#       new_row = [expr if expr!='rest' else str(1-row_sum) for expr in row]
#       new_exprs.extend(new_row)
#     p_expr=new_exprs
  return p_exprs

def expand_compound_expr(expr):
    all_subexpr=[]
    splitted=re.split("[+ - * /]+", expr)
    new_expr=expr
    for n, element in enumerate(splitted):
        new_expr = new_expr.replace(element, 'elmt'+str(n),1)
        subexpr='elmt'+str(n)+'='+element
        all_subexpr.append(str(subexpr))
    all_subexpr.append(str(new_expr)) 
  
    return all_subexpr
    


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

  

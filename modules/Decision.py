import anvil.server
import anvil.facebook.auth
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.users
from collections import defaultdict

import MyRandom
from random import random

# This is a module.
# You can define variables and functions here, and use them from any form. For example:
#
#    import Module2
#
#    Module2.say_hello()
#

def get_relations(edges, root=None):
  parent={}
  children={}
  nodes=[]
  
  for edge in edges:
    start_node, end_node = edge.split(',')
    if start_node in children:
      children[start_node].append(end_node)
    else:
      children[start_node]=[end_node]
    if start_node!=end_node:
      parent[end_node]= start_node
    nodes.append('start_node')
    nodes.append('end_node')
  
  nodes = list(set(nodes))
  
  end_nodes = [node for node in nodes if node not in parent.values()]
  root_node = set(children.keys()) - set(parent.keys())
  #if root!=root_node:
  # better to do this in get_leaf_path?  
  print(root)
  
  return root, parent, children, end_nodes

# def get_leaf_path(leaf, root=None):
#   if root:
#     del parent[root]
#   path = []
#   current_node=leaf
  
#   while True:
#     path = path.append(current_node)
#     if current_node in parent:
#       current_node = parent[leaf]
#     else:
#       break
#   path.reverse()
#   return path

def get_all_leaf_paths(edges, root=None):
  
  def get_leaf_path(leaf, root=None):
    if root:
      if root in parent:
        del parent[root]
    path = []
    current_node=leaf
    
    while True:
      path.append(current_node)
      if current_node in parent:
        current_node = parent[current_node]
      else:
        break
    path.reverse()
    return path
  
  parent={}
  children={}
  nodes=[]
  
  for edge in edges:
    start_node, end_node = edge.split(',')
    if start_node in children:
      children[start_node].append(end_node)
    else:
      children[start_node]=[end_node]
    if start_node!=end_node:
      parent[end_node]= start_node
    nodes.append(start_node)
    nodes.append(end_node)
  
  nodes = list(set(nodes))
  
  end_nodes = [node for node in nodes if node not in parent.values()]
  root_node = list(set(children.keys()) - set(parent.keys()))[0]

  print('root',root_node, 'parent',parent, 'children', children, 'end', end_nodes)
  
  if not root:
    root=root_node
    
  paths = []
  for node in end_nodes:
    paths.append(get_leaf_path(leaf=node, root=root))
  return paths

def get_attr_path(path, attr, node_data):
  return [node_data[node][attr] for node in path]
    
def calc_ev(paths, node_data_num, cost='c', benefit='u', prob='p'):
  ev=[]
  for path in paths:
    path_benefit = sum([node_data_num[node][benefit] for node in path])
    path_cost = sum([node_data_num[node][cost] for node in path])
    path_probability = [node_data_num[node][prob] for node in path]
    initial_p = path_probability[0]
    path_probability = [initial_p*prob for prob in path_probability[1:]][0]
    path_net_ev = (path_benefit - path_cost) * path_probability
    ev.append(path_net_ev)
  return sum(ev)
  
def calc_benefit(paths, node_data_num, benefit='u', prob='p'):
  benefits=[]
  for path in paths:
    path_benefit = sum([node_data_num[node][benefit] for node in path])

    path_probabilities = [node_data_num[node][prob] for node in path]
    path_probability = 1
    for p in path_probabilities:
      path_probability = path_probability*p

      benefits.append(path_benefit * path_probability)
  return sum(benefits)

def calc_cost(paths, node_data_num, cost='c', prob='p'):
  costs=[]
  for path in paths:
    path_cost = sum([node_data_num[node][cost] for node in path])
    path_probabilities = [node_data_num[node][prob] for node in path]
    path_probability = 1
    for p in path_probabilities:
      path_probability = path_probability*p
    
    path_cost = path_cost * path_probability
    costs.append(path_cost)
  return sum(costs)

def fix_missing(paths, node_data_num):
  for path in paths:
    for node in path:
      if 'p' not in node_data_num[node]:
        node_data_num[node]['p']=1
      if 'u' not in node_data_num[node]:
        node_data_num[node]['u']=0
      if 'c' not in node_data_num[node]:
        node_data_num[node]['c']=0
  return node_data_num



def text2eval(name_text_dict):
  expr={}
  
  for name, text in name_text_dict.items():
    expr={}
#     try:
#       content=float(text)
#     except:
    if text.split('(',1)[0] in distributions:
        content='random.'+content
    expr[name] = content

    return expr

def text2num_dict(name, defaults=None):
  """
  takes a dictionary and converts content (values) to numeric values: 
    string with just numbers become floats
    string with a text that correspond to a default, becomes the value fo the default
    string with a text describing a distribution, gets a random value from that distribution
  """
  exprs={}
  for name, expr in name.items():
    # a numeric?
    content=text2num(expr)
    exprs[name]=content
  return exprs

def text2num(expr, defaults=None):
  """
  takes a expression string as input and converts it to numeric values: 
    string with just numbers become floats
    string with a text that correspond to a default, becomes the value fo the default
    string with a text describing a distribution, gets a random value from that distribution
  """
  try:
    content=float(expr)
  except:
    # a defaul variable?
    if expr in defaults:
      content=float(defaults[expr])
    else:
      # a distribution
      distribution, args = expr.split('(',1)
      args=args.strip(')').split(',')
      
      param1 = float(args[0])
      if len(args)>1:
        param2 = float(args[1])
      if len(args)>2:
        param3 = float(args[2])
        
      if distribution=='normal':
        content=random.normal(param1, param2)
      elif distribution=='uniform':
        content=random.uniform(param1, param2)
      elif distribution=='beta':
        content=MyRandom.betavariate(param1, param2)
      elif distribution=='gamma':
        content=MyRandom.gammavariate(param1, param2) 
  return content


def psa_x_y(graph_data, node_data, edges, root=None):
  #root_node, parent, children, end_nodes = get_relationships(edges)
  
  defaults=graph_data['attrs']
  
  num_defaults=text2num(name=defaults)
  
  node_num = text2num(name=node_data, defaults=num_defaults)
  
  paths = get_all_leaf_paths(edges=edges, root=root)
  
  for path in paths:
    calc_sum(path, value=node_num)
    calc_mul(path, value=node_num)
    

  
  
 


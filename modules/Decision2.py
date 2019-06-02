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
def get_relations(edges, root=None):
  parent=defaultdict()
  children=defaultdict()
  
  for edge in edges:
    start_node, end_node = edge.split(',')
    if start_node in children:
      children[start_node].append(end_node)
    else:
      children[start_node]=[end_node]
    if start_node!=end_node:
      parent[end_node]= start_node
  
  end_nodes = [node for node in self.nodes if node not in parent.values()]
  root_node = set(children.keys()) - set(parent.keys())
  #if root!=root_node:
  # bettor to do this in get_leaf_path?  
  print(root)
  
  return root, parent, children, end_nodes

def get_leaf_path(leaf, root=None):
  root_node, parent, children, end_nodes = get_relationships(edges)
  if root:
    del parent[root]
  path = [leaf]
  while True:
    if current_node in parent:
      current_node = parent(leaf)
      path = path.append(current_node)
    else:
      break
  path.reverse()
  return path

def get_all_leaf_paths(edges, root=None):
  root_node, parent, children, end_nodes = get_relationships(edges)
  paths = []
  for node in end_nodes:
    paths.append(get_leaf_path(node))
  return paths

def get_attr_path(path, attr, node_data):
  return [node_data[node][attr] for node in path]
    
def calc_ev(cost, benefit, prob, edges, nodes, node_data, edge_data, graph_data, root=None):
  paths = get_all_leaf_paths(edges, root=root)
  ev=[]
  for path in paths:
    path_benefit = sum([node_data[node][num][benefit] for node in path])
    path_cost = sum([node_data[node][num][cost] for node in path])
    path_probability = [node_data[node][num][prob] for node in path]
    initial_p = path_probability[0]
    path_probability = [initial_p*prob for prob in path_probability[1:]][0]
    path_net_ev = (path_benefit - path_cost) * path_probability
    ev.append(path_net_ev)
  return sum(ev)
  
def calc_benefit(cost, benefit, prob, edges, nodes, node_data, edge_data, graph_data, root=None):
  paths = get_all_leaf_paths(edges)
  benefit=[]
  for path in paths:
    path_benefit = sum([node_data[node][num][benefit] for node in path])
    path_probability = [node_data[node][num][prob] for node in path]
    initial_p = path_probability[0]
    path_probability = [initial_p*prob for prob in path_probability[1:]][0]
    benefit.append(path_benefit * path_probability)
    return sum(benefit)

def calc_cost(cost, benefit, prob, edges, nodes, node_data, edge_data, graph_data, root=None):
  paths = get_all_leaf_paths(edges)
  cost=[]
  for path in paths:
    path_cost = sum([node_data[node][num][cost] for node in path])
    path_probability = [node_data[node][num][prob] for node in path]
    initial_p = path_probability[0]
    path_probability = [initial_p*prob for prob in path_probability[1:]][0]
    path_cost = path_cost * path_probability
    cost.append(path_cost)
  return sum(cost)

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

def text2num(text, defaults):
  exprs={}
  
  for name, expr in name.items():
    try:
       content=float(expr)
    except:
      if text.split('(',1)[0] in distributions:


    return expr
  


def plot_psa():
   figure = Plot()
    costs = calc_costs():
          figure.data = [
            go.Scatter(x = list(2,4,6),
                       y = list(8,11,14),
                       marker = go.Marker(
                        color= 'rgb(16, 32, 77)'
                        ))]


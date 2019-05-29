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

def make_pykov_dict_from_edges(edges=None, attr='p'):
  prob = defaultdict(dict)
  for edge, content in edges.items():
    start_node, end_node = edge.split(',')
    prob[(start_node, end_node)] = content[attr]
  return prob

def make_pykov_dict_from_nodes(nodes=None, attr='p'):
  result = defaultdict(dict)
  for node, content in nodes.items():
    result[node] = content[attr]
  return result


def make_matrix_from_edges(edges=None, attr='p'):
  prob = defaultdict(dict)
  for edge, content in edges.items():
    start_node, end_node = edge.split(',')
    prob[start_node][end_node] = content[attr]
  return prob

def attrs_from_nodes(nodes=None, attr='p'):
  attrs = defaultdict(dict)
  for node, content in edges.items():
    attrs[node] = content[attr]
  return attrs
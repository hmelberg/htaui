from ._anvil_designer import TreeGuiTemplate
from anvil import *
import plotly.graph_objs as go
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.users

# not implemented in skulpt
#from decimal import *
#from fractions import Fraction

from collections import defaultdict
import math
from datetime import datetime, timedelta
import random
import time

from decision import *


# colors
color_node = "#838b8b"
color_edge = "#bebebe" # "#c1cdcd"
color_selected = "#00BFFF"
color_unfocus = '#000000' # black text
color_focus = '#00BFFF' # blue 
color_text = '#000000' # black 

distributions=[('Distribution', 'Parameters()'),
  ('beta', 'beta(a, b)'),
  ('gamma', 'gamma(shape, scale'),
  ('normal', 'normal(loc, scale)'),
  ('triangular', 'triangular(left, mode, right)'),
  ('uniform', 'uniform(low, high)'),
  ('binomial', 'binomial(n, p)'),
  ('chisquare', 'chisquare(df)'),
  ('choice', 'choice(items_list, replace_bool, p_list)'),
  ('dirichlet', 'dirichlet(alpha)'),
  ('exponential', 'exponential(scale)'),
  ('f', 'f(dfnum, dfden)'),
  ('geometric', 'geometric(p)'),
  ('gumbel', 'gumbel(loc, scale)'),
  ('hypergeometric', 'hypergeometric(ngood, nbad, nsample)'),
  ('laplace', 'laplace(loc, scale)'),
  ('logistic', 'logistic(loc, scale)'),
  ('lognormal', 'lognormal(mean, sigma)'),
  ('logseries', 'logseries(p)'),
  ('multinomial', 'multinomial(n, pvals)'),
  ('pareto', 'pareto(a)'),
  ('poisson', 'poisson(lam)'),
  ('power', 'power(a)'),
  ('rand', 'rand(a_list)'),
  ('randint', 'randint(low, high)'),
  ('randn', 'randn(a_list)'),
  ('random', 'random_sample()'),
  ('ranf', 'random_sample()'),
  ('rayleigh', 'rayleigh(scale)'),
  ('sample', 'random_sample()'),
  ('vonmises', 'vonmises(mu, kappa)'),
  ('wald', 'wald(mean, scale)'),
  ('weibull', 'weibull(a)'),
  ('zipf', 'zipf(a)')]

distributions=[('Distribution', 'Parameters()'),
  ('beta', 'beta(a, b)'),
  ('gamma', 'gamma(shape, scale'),
  ('normal', 'normal(loc, scale)'),
  ('triangular', 'triangular(left, mode, right)'),
  ('uniform', 'uniform(low, high)'),
  ('exponential', 'exponential(scale)'),
  ('lognormal', 'lognormal(mean, sigma)'),
  ('logseries', 'logseries(p)'),
  ('multinomial', 'multinomial(n, pvals)'),
  ('pareto', 'pareto(a)'),
  ('weibull', 'weibull(a)')]


class TreeGui(TreeGuiTemplate):
  def __init__(self,  model_id=None, **properties):
    self.init_components(**properties)
    
    self.down_x=None
    self.down_y=None
    self.down_node=None
    self.down_edge = None
    self.down_time=datetime.utcnow()
    self.down_object=None
    
    self.down_x_previous=None
    self.down_y_previous=None
    self.down_node_previous=None 
    self.down_time_previous=None
    
    self.down_down_delta_time = None
    
    self.up_x=None
    self.up_y=None
    self.up_node=None
    self_up_edge=None
    self.up_time=None
    self.up_object=None

    self.node = defaultdict(dict)
    self.edge = defaultdict(dict)
    
    self.node_data = defaultdict(dict)
    self.edge_data = defaultdict(dict)
    self.graph_data = defaultdict(dict)
    
    self.node_data_num = defaultdict(dict)
    self.edge_data_num = defaultdict(dict)
    self.graph_data_num = defaultdict(dict)
      
    self.attrs_content={}
    
    self.zoom=1
    self.radius=20
   
    self.edge_length = 30
    self.horizontal_space = 80
    self.vertical_space = 80
    self.graph.font = "18px sans-serif"
    self.graph.font_size_node_name = "12px sans-serif"
    
    
    self.mouse_left_button='up' 
    self.mouse_x=None
    self.mouse_y=None
  
    self.node['root']={}
    self.node['root']['name'] = 'root'
    self.node['root']['type'] = 'decision'
    self.node['root']['x'] = 40
    self.node['root']['y'] = 40
    self.node['root']['level'] = 0
    self.node['root']['path'] = 'root'
    self.node['root']['color'] = 'root'
    self.node['root']['shape'] = 'square'

    self.distribution_drop_down.items = distributions
    
    self.node_shapes = ['square', 'circle', 'triangle']
    
    self.cooperation=False
    
    self.model_name = None
    self.model_version = None 
    self.model_id = None
    
    
    
    self.parent_node=None 
    self.node_children_nodes=None
    self.root_node='root'
    self.end_nodes=None
    
    user = anvil.users.get_user()
    self.user_name = user['email']

    
    if model_id:
      self.load_click(model_id=model_id)
    else:  

        model=self.pack_model()
        self.model_name='No name, not saved'    
        self.model_version = 'No version description' 
        
        text = self.model_version
        
        self.model_versions_dd.items = [(text, self.model_id)]

    
    models = anvil.server.call('get_models', user=self.user_name, category='tree')
    models.append('No name, not saved')
    self.model_name_dd.items=models
    self.model_name_dd.selected_value=self.model_name
    

    self.redraw_graph()  
    
    self.graph_data['meta']['category']='tree'

      
  def pack_model(self):
    model={}
    model['nodes']=self.node
    model['edges']=self.edge
    model['node_data']=self.node_data
    model['edge_data']=self.edge_data
    model['graph_data']=self.graph_data
    return model 
  
#     # alternative approch, maybe better
#     self.color=defaultdict(dict)
#     self.shape=defaultdict(dict)
    
#     self.color['root']='blue'
#     self.shape['root']='square'
    
#     color = self.color[node]
#     vs
#     color = self.node[node]['color']
# and combination, using functons (inefficient?)
#     allow function lookup og node property: self.color(node)
#     3rd option:
#     color = self.color(node)

# also remember, store, vs. search, remember vs. find, synchronization, complexity
# example: end_nodes, children, etc
# id path solution

    
  @property
  def nodes(self):
    return list(self.node.keys())
    
  def xy(self, node):
    return (self.node[node]['x'], self.node[node]['y'])
  
  def xpos(self, node):
    #print('node', node)
    return self.node[node]['x']
  
  def ypos(self, node):
    #print('node', node)
    return self.node[node]['y'] 
  
  def edge_xyxy(self, edge):
    xyxy = (self.xpos(edge[0]), self.ypos(edge[0]),self.xpos(edge[1]), self.ypos(edge[1]))
    
  def node_under_mouse(self,x,y):
    answer='air'
    if self.node:
      distance= [((x - self.xpos(node))**2) + ((y-self.ypos(node))**2) for node in self.node.keys()]
      
      if min(distance)<self.radius*self.radius:
          closest =  distance.index(min(distance))
          answer=self.node.keys()[closest]
    return answer
  
## GUI functions
  def edge_under_mouse(self,x,y):
    answer='no'
    for edge in self.edge.keys():
      # edge from one node to another
      start_node, end_node = edge.split(',')
      if start_node != end_node:
        x1, y1 = self.xy(start_node)
        x2, y2 = self.xy(end_node)
        distance = DistancePointLine(x ,y, x1, y1, x2, y2)
        #maybe better to check all and find minimum before breaking out (on todolist)
        if distance<10:
          answer=edge
          break
      # edge from a node to itself
      elif start_node==end_node:
        edge_x, edge_y = self.xy(start_node)
        edge_x=edge_x+self.radius-(self.radius/4)
        edge_y=edge_y-self.radius+(self.radius/4)
        r=self.radius/2
        distance=(x - edge_x)**2 + (y-edge_y)**2
        distance=math.sqrt(distance)
        if distance<self.radius/2:
          answer=edge
          break
    return answer
  
  def graph_mouse_down(self, x, y, button, **event_args):
    self.mouse_left_button='down'
    self.down_time_previous=self.down_time
    self.down_time=datetime.utcnow()
    self.down_down_delta_time= (self.down_time - self.down_time_previous).microseconds

    
    self.down_node_previous = self.down_node
   
    self.down_node=self.node_under_mouse(x, y)
    
    # nodes take precedence over edges if hit both
    if self.down_node!='air':
      self.down_object='node'
    else:
      self.down_edge=self.edge_under_mouse(x,y)
      if self.down_edge=='no':
        self.down_object='air'
      else:
        self.down_object='edge'

    self.down_x_previous=self.down_x
    self.down_y_previous=self.down_y

    self.down_x=x
    self.down_y=y
      
  
  def graph_mouse_up(self, x, y, button, **event_args):
    self.mouse_left_button='up'
    self.up_time = datetime.utcnow()
    down_up_delta_time = (self.up_time - self.down_time).microseconds
    
    if self.down_time_previous:
      down_previous_up_delta_time = (self.up_time - self.down_time_previous).microseconds
    
    up_node=self.node_under_mouse(x,y)
    self.up_node=up_node
    
    up_edge=self.edge_under_mouse(x,y)
    self.up_edge=up_edge
    
    up_x=x
    up_y=y
   
    self.up_x=x
    self.up_y=y
    
    moved=(self.down_x-up_x)**2+(self.down_y-up_y)**2
    
    # clicked on edge
    if self.down_object=='edge' and (down_up_delta_time<500000):
      self.node_dropdown.border=color_unfocus
      
      self.make_attrs_gui()
      self.edge_dropdown.selected_value=self.down_edge
      self.redraw_graph()
      self.draw_edge(self.down_edge, fill_color=color_selected)
      self.object_name.focus()
      
    # create new node and edge
    # double click on same node
    elif (self.down_node==self.down_node_previous) and (self.down_node!='air') and (self.down_down_delta_time<200000):
      vertical=self.vertical_space
      horizontal=self.horizontal_space
      
      parent=defaultdict()
      children=defaultdict()
      
      for node in self.edge.keys():
        start_node, end_node = node.split(',')
        if start_node in children:
          children[start_node].append(end_node)
        else:
          children[start_node]=[end_node]
        if start_node!=end_node:
          parent[end_node]= start_node
      
      end_nodes = [node for node in self.nodes if node not in parent.values()]
      
      current_y=self.ypos(self.down_node)
      current_x=self.xpos(self.down_node)
      self.object_name.visible=True
      self.object_name.focus()
      
      
      
      # new node comes last, after all the decendants
      # no existing children - just extend
      if self.down_node not in children:
        new_node_y=current_y 
        new_node_x=current_x + self.horizontal_space
      # have children, put new node at bottom of decendant list
      else:               
        paths = [self.node[node]['path'] for node in self.node.keys()]
        current_path = self.node[self.down_node]['path']
        relevant = [path for path in paths if path.startswith(current_path)]
        relevant_y = [self.ypos(path.split('.')[-1]) for path in relevant]
        max_y = max(relevant_y)
        #max_y_node = relevant[idx].split('.')[-1]
        
        kids = children[self.down_node]
        kids_y = [self.ypos(node) for node in kids]
        max_y_kids=max(kids_y)
        new_node_y = max_y + self.vertical_space
        new_node_x = current_x + self.horizontal_space
        delta = (new_node_y - max_y_kids)
        
      # all nodes on or below NEW node shift one full distance down
        for node in self.nodes:
          if self.node[node]['y']>=new_node_y:
            self.node[node]['y']=self.node[node]['y']+self.vertical_space
  
          
        # parent node itself shifts half delta down, unless it has no children
        if self.down_node in children:
          self.node[self.down_node]['y'] = self.node[self.down_node]['y'] + (0.5*delta)
      
        #also shift all parents (above only?) by half delta
        x=1
        node=self.down_node
        while x:
          if node in parent:
            node=parent[node]
            if self.node[node]['y']<new_node_y:
              self.node[node]['y'] = self.node[node]['y'] + 0.5 *delta
            else:
              self.node[node]['y'] = self.node[node]['y'] - 0.5 *delta

              
          else:
            x=False
             
        
      current_y=self.ypos(self.down_node)
      current_x=self.ypos(self.down_node)

      
      i=len(self.node)+1
      parent_path = self.node[self.down_node]['path']
      
      node_id = 'node ' + str(i)
      
      while node_id in self.node.keys():
        node_id = 'node ' + str(i)
        i=i+1
      self.node[node_id]={} 
      
      self.node[node_id]['name']=node_id  
      self.node[node_id]['x']=new_node_x
      self.node[node_id]['y']=new_node_y      
      self.node[node_id]['path']=parent_path +'.'+ node_id
      self.node[node_id]['color']=color_node
      self.node[node_id]['type']='chance'
      self.node[node_id]['shape']='circle'


      
      edge_id=self.down_node+','+node_id
      self.edge[edge_id]={}
      down_node_name = self.node[self.down_node]['name']
      edge_name = down_node_name + ' to ' + node_id
      self.edge[edge_id]['name'] = edge_name
      self.edge[edge_id]['start_node'] = self.down_node
      self.edge[edge_id]['end_node'] = node_id
      self.edge_dropdown.items=[(self.edge[edge]['name'],edge) for edge in self.edge.keys()] 
      
      
      items=[ (self.node[node_id]['name'], node_id) for node_id in self.node.keys()] # maybe possible to just append?
      self.node_dropdown.items=items
      self.object_name.placeholder=self.node[node_id]['name']
      self.node_dropdown.selected_value = node_id
      self.down_node=node_id
      self.object_name.focus()
      self.redraw_graph()
      self.draw_node(self.down_node, fill_color=color_selected)     

    
    # select node - then select what to do with it
    elif (self.down_node!='air') and (self.up_node!='air') and (moved<4) and (self.down_node==self.up_node) and (down_up_delta_time<500000):
      self.node_dropdown.selected_value = self.down_node
      self.make_attrs_gui()
      self.object_name.placeholder=self.node[self.down_node]['name']
      x, y = self.xy(self.down_node)
      self.redraw_graph()
      self.draw_node(self.down_node, fill_color =color_selected )
#       nnode=self.down_node
#       print('selected', x, y,self.down_node,
#             'path',self.node[nnode]['path'],
#            'x',self.node[nnode]['x'] ,
#            'y',self.node[nnode]['y'] )
      self.object_name.focus()
    
#     # long click on same node is delete (ask for confirmation?)
#     elif (self.down_node!='air') and (self.up_node==self.down_node) and (moved<6) and (down_up_delta_time>500000):
#       #print('delete')
#       self.delete_node_click()
      
#     # long click on same edge is delete (ask for confirmation?)
#     elif (self.down_edge!='air') and (moved<6) and (down_up_delta_time>500000):
#       #print('delete')
#       self.delete_edge_click()
      
    # create self reference
    # click on node, move 
    elif (self.down_node!='air') and (moved>10) and (self.down_node==self.up_node):
      #print('self reference', x, y,self.down_node)
      self.draw_self_reference(self.down_node)
      edge_id=self.down_node+','+self.down_node
      self.edge[edge_id]={}
      node_name = self.node[self.down_node]['name']
      edge_name = 'prob '+ node_name + ' to ' + node_name
      self.edge[edge_id]['name'] = edge_name
      self.edge[edge_id]['start_node'] = self.down_node
      self.edge[edge_id]['end_node'] = self.down_node
      self.edge_dropdown.items=[(self.edge[edge]['name'],edge) for edge in self.edge.keys()] 
      self.redraw_graph()
      
    #panning
    elif (self.down_node=='air') and (up_node =="air") and (moved>50):
      delta_x=up_x-self.down_x
      delta_y=up_y-self.down_y
      for node in self.node.keys():
        self.node[node]['x'] = self.node[node]['x']+delta_x
        self.node[node]['y'] = self.node[node]['y']+delta_y 
      self.redraw_graph()
    
    # create edge (click on node and release on node)
    elif (self.down_node!='air') and (self.up_node !='air') and (self.down_node != up_node):
      edge_id=(self.down_node, self.up_node)
      self.edge[edge_id]={}
      down_node_name = self.node[self.down_node]['name']
      up_node_name = self.node[self.up_node]['name']
      edge_name = down_node_name + ' to ' + up_node_name
      self.edge[edge_id]['name'] = edge_name
      self.edge[edge_id]['start_node'] = self.down_node
      self.edge[edge_id]['end_node'] = self.up_node
      self.edge_dropdown.items=[(self.edge[edge]['name'],edge) for edge in self.edge.keys()] 
      self.redraw_graph()
     
    # if let go in free space, move node (and its edges ... or maybe just not allow node moving?)
    elif (self.down_node !='air') and (up_node=='air'):
      self.node[self.down_node]['x'] = up_x
      self.node[self.down_node]['y'] = up_y
      self.redraw_graph()

## CANVAS DRAWING FUNCTIONS    
  def draw_circle(self, x,y,r=20, fill_color = color_node):
    c = self.graph
    c.begin_path()
    c.arc(x, y, r, 0, 2 * 3.1418)
    c.close_path()
    c.stroke_style = fill_color
    c.line_width = 5
    c.fill_style = fill_color
    c.fill()
    c.stroke()
    
  def draw_node(self, node, r=None, fill_color=None):
    if r:
      r=r
    else:
      r=self.radius

    if fill_color:
      color=fill_color
    elif node in self.node[node]['color']:
      color = self.node[node]['color']
    else:
      color = color_node

    x, y = self.xy(node)
    c = self.graph
    c.begin_path()
    c.arc(x, y, r, 0, 2 * 3.1418)
    c.close_path()
    
    c.stroke_style = color
    c.line_width = 5
    c.fill_style = color
    c.fill()
    c.stroke()
    c.font = self.graph.font_size_node_name
    
    label = self.node[node]['name']
    length = c.measure_text(label)
    x=x-int(length/2)
    #print('drawing node', label, length, x)
    #y = y - int(self.radius/2)
    #c.scale(1.5, 1.5)
    c.fill_style=color_text
    
    c.fill_text(label, x, y)
    #c.scale(2/3,2/3)
    
  
  def draw_line(self, x1, y1, x2, y2, direction=1, fill_color=color_edge):
    
    angle = math.atan2(y2-y1,x2-x1)
    headlen=10
    
    c = self.graph
    c.begin_path()
    c.move_to(x1,y1)
    c.line_to(x2,y2)
    c.move_to(x2,y2)
    c.line_to(x2-headlen*math.cos(angle-math.pi/6),y2-headlen*math.sin(angle-math.pi/6))
    c.move_to(x2,y2)
    c.line_to(x2-headlen*math.cos(angle+math.pi/6),y2-headlen*math.sin(angle+math.pi/6))
    c.close_path()

    c.stroke_style = fill_color
    c.line_width = 2
    c.fill_style = fill_color

    c.fill()
    c.stroke()
  
  
  def draw_self_reference(self, node, r = 5, color=color_edge):
    x, y = self.xy(node)
    x=x+self.radius-(self.radius/4)
    y=y-self.radius+(self.radius/4)
    r=self.radius/2
          
    c = self.graph
    c.begin_path()
    c.arc(x, y, r, 1 *3.1418 , 0.5 * 3.1418)
    
    # try to draw arrow
    # one end of self-reference circle
#     x=x-self.radius-(self.radius/3)
#     #y=y+self.radius-(self.radius/3)
    
#     angle=1*3.1418
#     headlen=5
#     c.line_to(x-headlen*math.cos(angle-math.pi/6),y-headlen*math.sin(angle-math.pi/6))
#     c.move_to(x,y)
#     c.line_to(x-headlen*math.cos(angle+math.pi/6),y-headlen*math.sin(angle+math.pi/6))
#     #c.close_path()
    c.stroke_style = color
    c.line_width = 2
    #c.fill_style = fill_color
    #c.fill()
    c.stroke()
      
  
  def draw_edge_from_to(self, start_node, end_node):
    x1, y1 = self.xy(start_node)
    x2, y2 = self.xy(end_node)
    self.draw_line(x1,y1, x2, y2)
  
  def draw_edge(self, edge, fill_color=color_edge):
    start_node, end_node = edge.split(',')
    x1, y1 = self.xy(start_node)
    x2, y2 = self.xy(end_node)
    if start_node==end_node:
      self.draw_self_reference(start_node, color=fill_color) 
    else:
      self.draw_line(x1,y1, x2, y2, fill_color=fill_color) 
  
  def redraw_graph(self):
    c = self.graph
    c.begin_path()
    c.clear_rect(0,0,c.get_width(),c.get_height())
    c.close_path()
    
    for edge in self.edge.keys():
      self.draw_edge(edge)
    
    for node in self.node.keys():
      self.draw_node(node, fill_color=color_node)

## TOOLTIPS CHANGE  
  def graph_mouse_move(self, x, y, **event_args):
    node = self.node_under_mouse(x, y)
    if node=='air':
      self.tooltip=None
      #self.tooltip=str(x) + ',' + str(y)
    else:
      self.tooltip=self.node[node]['name']
      #self.tooltip=str(x) + ',' + str(y)


  def update_attributes_click(self, **event_args):
    if self.down_object=='edge':
      for attr, content in self.attrs_content.items():
            self.edge_data[self.down_edge][attr]=content.text
    else:
      for attr, content in self.attrs_content.items():
            self.node_data[self.down_node][attr]=content.text
  
  def make_attrs_gui(self):
    attrs_name={}
    attrs_content={}
    node=self.node_dropdown.selected_value
    self.attr_grid.clear()
    i=0

    if self.down_object=='edge':
      attrdict = self.edge_data[self.down_edge]
    elif self.down_object =='node':
      attrdict = self.node_data[self.down_node]
    elif self.down_object == 'model':
      attrdict = self.graph_data['model_attrs']
    elif self.down_object == 'version':
      attrdict = self.graph_data['version_attrs']
    
    for attr, content in attrdict.items():
      attrs_name[attr] = Label(text=attr)
      attrs_content[attr] = TextBox(text=str(content))
      row = chr(65+i)
      i=i+1
      self.attr_grid.add_component(attrs_name[attr], row=row, col_xs=0, width_xs=2)
      self.attr_grid.add_component(attrs_content[attr], row=row, col_xs=3, width_xs=8)
      attrs_content[attr].set_event_handler("pressed_enter", self.update_attributes_click)
    self.attrs_content=attrs_content
        
     
  def node_dropdown_change(self, **event_args):
    self.down_object='node'
    self.node_dropdown.foreground = color_focus
    self.edge_dropdown.foreground = color_unfocus
    self.down_node=self.node_dropdown.selected_value
    self.object_name.placeholder=self.down_node
    self.redraw_graph()
    self.draw_node(self.down_node, fill_color=color_selected)
    self.make_attrs_gui()

  def add_attribute_click(self, **event_args):
    if self.down_object=='edge':
      self.edge_data[self.down_edge][self.node_attribute_name.text]=self.node_attribute_value.text
    elif self.down_object=='node':
      self.node_data[self.down_node][self.node_attribute_name.text]=self.node_attribute_value.text
    self.node_attribute_value.text=None       
    self.make_attrs_gui()

    
  def delete_node_click(self, **event_args):
    del self.node[self.down_node]
    # remove all edges that point to or from the deleted node
    self.edge = {edge_id:attrs for edge_id, attrs in self.edge.items() if self.down_node not in edge_id}
    self.redraw_graph()
  
  def delete_edge_click(self, **event_args):
    del self.edge[self.down_edge]
    self.redraw_graph()

  def node_attribute_value_pressed_enter(self, **event_args):
    if self.down_object=='node':
      self.node_data[self.down_node][self.node_attribute_name.text]=self.node_attribute_value.text
    elif self.down_object=='edge':
      self.edge_data[self.down_edge][self.node_attribute_name.text]=self.node_attribute_value.text
    elif self.down_object=='model':
      self.graph_data['model_attrs'][self.node_attribute_name.text]=self.node_attribute_value.text
    elif self.down_object=='version':
      self.graph_data['version_attrs'][self.node_attribute_name.text]=self.node_attribute_value.text
    self.make_attrs_gui()
    self.node_attribute_value.text=None
   

  def edge_dropdown_change(self, **event_args):
    """This method is called when an item is selected"""
    #self.node_dropdown.selected_value=None
    self.down_object='edge'
    self.node_dropdown.foreground = color_unfocus
    self.edge_dropdown.foreground = color_focus
    new_edge=self.edge_dropdown.selected_value
    self.make_attrs_gui()
    self.redraw_graph()
    self.draw_edge(new_edge, fill_color = color_selected)
    self.make_attrs_gui()
    self.object_name.placeholder = self.edge[new_edge]['name']
    # also set self.down_edge = ?
    # also pan (move) canvas to object if it is outside current view
  
  def zoom_in_click(self, **event_args):
      z=-0.1  
      for node in self.node.keys():
        self.node[node]['x'] = (1+z)*self.node[node]['x'] -(z*self.down_x) 
        self.node[node]['y'] = (1+z)*self.node[node]['y'] -(z*self.down_y) 
      
      # approximately ok, but maybe not ok enough
      self.radius=self.radius*(1+z)
      self.vertical_space=self.vertical_space*(1+z)
      self.horizontal_space=self.horizontal_space*(1+z)

      self.redraw_graph()

  def zoom_out_click(self, **event_args):
      z=0.1 
      for node in self.node.keys():
        self.node[node]['x'] = (1+z)*self.node[node]['x'] -(z*self.down_x) 
        self.node[node]['y'] = (1+z)*self.node[node]['y'] -(z*self.down_y)
     
    # approximately ok, but maybe not ok enough
      self.radius=self.radius*(1+z)
      self.vertical_space=self.vertical_space*(1+z)
      self.horizontal_space=self.horizontal_space*(1+z)
      self.redraw_graph()

      
  def object_name_pressed_enter(self, **event_args):
    """
    renames selected object
    """
    if self.down_object=='edge':
      #nid = self.edge_dropdown.selected_value
      nid = self.down_edge
#       print(nid)
      new_name = self.object_name.text
      self.edge[nid]['name'] = self.object_name.text
      self.object_name.text=''
      self.object_name.placeholder=new_name
      items=[ (self.edge[edge_id]['name'], edge_id) for edge_id in self.edge.keys()] # maybe possible to just append?
      self.edge_dropdown.items=items
      self.edge_dropdown.selected_value=nid
      
    elif self.down_object=='node':
      nid = self.down_node
      #nid = self.node_dropdown.selected_value
      #print(nid)
      old_name = self.node[nid]['name']
      new_name = self.object_name.text
      self.node[nid]['name'] = self.object_name.text
      self.object_name.text=''
      
      
      # also rename edge names (automatically by default?)
      new_edge=defaultdict(dict)
      for edge, content in self.edge.items():
        start_name, end_name = content['name'].split(' to ')
        print('start, end, old, new',start_name, end_name, old_name, new_name)
        if start_name==old_name:
          start_name = new_name
        if end_name==old_name:
          end_name=new_name
        new_edge_name=start_name + ' to '+end_name
        new_edge[edge]=content
        new_edge[edge]['name'] = new_edge_name
      self.edge=new_edge
      
      self.object_name.placeholder=new_name
      
      self.fill_node_edge_dd()
      self.node_dropdown.selected_value=nid
      
      self.redraw_graph()
      self.draw_node(self.down_node, fill_color=color_selected) 
    self.object_name.visible=False


  
  def path_name(self, node_id):
    parent={}
    for node in self.edge.keys():
      start_node, end_node = node.split(',')
      if start_node!=end_node:
        parent[end_node]= start_node 
    
    #mother_id = parent[node_id]
    #mother = self.node[mother_id]['name']
      
    path=self.node[node_id]['name']
    #path_id = mother_id
    
    # yes! recursion!
    while node_id in parent:
      node_id = parent[node_id]
      node_name = self.node[node_id]['name']
      path = node_name +'.'+path
      #path_id = mother_id +'.'+path_id
      #mother_id = parent[mother_id]
      #mother = self.node[mother_id]['name']
      
    return path
  
  def assign_level(self):
    # first assign level information to all nodes, used get structure of nodes and for storting (to get children under their parents)
    # logic: 1.2.3 = third child of second child of root
    parent=defaultdict()
    children=defaultdict()
    
    for node in self.edge.keys():
      start_node, end_node = node.split(',')
      if start_node in children:
        children[start_node].append(end_node)
      else:
        children[start_node]=[end_node]
      if start_node!=end_node:
        parent[end_node]= start_node
        
    root_node = [node for node in self.nodes if node not in parent.keys()]
    self.node[root_node[0]]['level']=str(1)
   
    parents = root_node
   
    while True:
      all_kids=[]
      parent_no=1

      for parent in parents:
        kid_no=1
        if parent in children:
          kids=children[parent]
          all_kids.extend(kids)
          for kid in kids:
            self.node[kid]['level']=self.node[parent]['level'] +'.'+str(kid_no)
            kid_no=kid_no + 1
      parents=all_kids
      
      if len(parents)==0:
        break
    #print('levels', self.node)
    
  def graph2string_click(self, indent=4, **event_args):
    """This method is called when the button is clicked"""
    
    # first assign level information to all nodes, used get structure of nodes and for storting (to get children under their parents)
    # logic: 1.2.3 = third child of second child of root
    self.assign_level()
    
    # use the information about node level to construct the correct layout of a string with the model
    model=[]
    
    for node, content in self.node.items():
      level = content['level']
      name = content['name']
      indent = content['path'].count('.')
      
      model.append((level, name, indent))
      
      if node in self.node_data:
        indent=indent+1
        attr_no=1
        for attr, value in self.node_data[node].items():
          level=level + '.' + str(attr_no)
          attr_text=attr+' = '+str(value)
          model.append((level,attr_text, indent))
          attr_no = attr_no + 1
    model.sort()
    rows=[]
    
    for y, node in enumerate(model):
        indent=node[2]*4*" "
        name = node[1]
        row=indent + name
        rows.append(row)
    model_text = "\n".join(rows)
    #print(model_text)
    self.model_text.text=model_text
    return model_text
  


  def string2graph_click(self, **event_args):
    x=40
    y=40
    dx=80
    dy=80
    
    text=self.model_text.text
    nodes_from_str, data_from_str = anvil.server.call("_str2model", text)
    #print(nodes_from_str)
    #print(data_from_str)

    edge=defaultdict(dict)
    node=defaultdict(dict)
    node_data=defaultdict(dict)
    
    for i, node_id in enumerate(nodes_from_str):
      if '.' in node_id:
        indent=node_id.count('.')
        name=node_id.split('.')[-1]
      else:
        indent=0
        name=node_id
      #new_id = 'node ' +str(i)
      new_id = node_id.replace('.','_')

      node[new_id]={}
      node[new_id]['name'] = name
      
      path_nodes = node_id.split('.')
      expanded_nodes = ['_'.join(path_nodes[:i+1]) for i in range(len(path_nodes))]
      path = '.'.join(expanded_nodes)
      path = path.strip('.')
      #print(new_id, node_id, path)
      node[new_id]['path']=path
                                 
      #y=y+dy
      #print('node', node_id, name)
    
      names = node_id.split('.')
      #print(names)
      #print(names[0:-1])
      
      if len(names)>1:
        for n, name in enumerate(names[0:-1]):
          start_node_id = "_".join(names[0:n+1])
          end_node_id = "_".join(names[0:n+2])
          edge_id = start_node_id+','+ end_node_id
          edge_name= start_node_id.split('_')[-1] + ' to ' + end_node_id.split('_')[-1]
          #print('edge', edge_name, start_node_id, end_node_id)
          edge[edge_id]={}
          edge[edge_id]['name']=edge_name
          edge[edge_id]['start_node']=start_node_id
          edge[edge_id]['end_node']=end_node_id
          #print('edge',edge_id, edge_name)
    
      if node_id in data_from_str:
        node_data[new_id] = {}
        for attr, value in data_from_str[node_id].items():
          node_data[new_id][attr] = value
    #print('node',node)
    #print('edge', edge)
    self.node = node
    self.edge = edge
    self.node_data = node_data
    node_items = [(node[new_id]['name'], new_id) for new_id in node.keys()]
    edge_items = [(edge[edge_id]['name'], edge_id) for edge_id in edge.keys()]
    self.node_dropdown.items=node_items
    self.edge_dropdown.items=edge_items
    
    self.assign_level()
    self.node_positions()
    
    self.redraw_graph()
    #anvil.server.call('get_coordinates', edge)
    
    
  def graph_show(self, **event_args):
    """This method is called when the Canvas is shown on the screen"""
    self.redraw_graph()
#     c = self.graph
#     c.begin_path()
#     c.arc(100, 200, 20, 0, 2 * 3.1418)
#     c.close_path()
#     c.stroke_style = color_node
#     c.line_width = 5
#     c.fill_style = color_node
#     c.fill()
#     c.stroke()

  def clear_graph_click(self, **event_args):
    """This method is called when the button is clicked"""
    self.node=defaultdict(dict)
    self.edge=defaultdict(dict)

    self.node_data=defaultdict(dict)
    self.edge_data=defaultdict(dict)
    
    self.node['root']={}
    self.node['root']['name'] = 'root'
    self.node['root']['type'] = 'decision'
    self.node['root']['x'] = 40
    self.node['root']['y'] = 40
    self.node['root']['level'] = 0
    self.node['root']['path'] = 'root'
    
    self.redraw_graph()

  def drop_down_1_change(self, **event_args):
    """This method is called when an item is selected"""
    self.node[self.down_node]['type']=self.type_dropdown.selected_value


  def pretty_graph_btn_click(self, **event_args):
    """This method is called when the button is clicked"""
    #G = anvil.server.call('graph2nx', nodes=self.node, edges=self.edge, node_data=self.node_data, edge_date=self.edge_data)
    img = anvil.server.call('drawdag', nodes=self.node, edges=self.edge, node_data=self.node_data, edge_data=self.edge_data)
    self.pretty_graph.source=img

  def save_click(self, **event_args):
    model=self.pack_model()
    anvil.server.call("save_existing_model",
                        model=model,
                        name=self.model_name, 
                        user=self.user_name,
                        version=self.model_version,
                        model_id = self.model_id,
                        category='tree')
    
      
  def load_click(self, model_id=None, **event_args):
    """This method is called when the button is clicked"""
    if model_id is None:
      models = anvil.server.call('get_models', user=self.user_name, category='tree')
      t = DropDown(items=models)
      c = confirm("Select model to be loaded", content=t, buttons=[('OK', 'ok'), ('Cancel', 'cancel')])
      name=t.selected_value
      model=anvil.server.call('load_latest_row_by_name', 
                              user=self.user_name, 
                              name=name,
                             category='tree')
    else:
      model=anvil.server.call('load_row_by_id', row_id=model_id)
      
    content=model['content_dict']
    self.model_name = model['name']
    self.model_version = model['version']
    self.model_id = model.get_id()
    
    user_name = self.user_name
    model_name=self.model_name
    
    self.model_name_dd.selected_value = self.model_name
    
    versions = anvil.server.call('get_version2id_list', 
                                 user=user_name,
                                 model_name=model_name,
                                category='tree')
    
    self.model_versions_dd.items = versions
    #self.model_versions_dd.selected_value = versions[0]
    print('version', versions[0])
    #self.model_id = versions[0][1]
    
    
    self.node_data = defaultdict(dict)
    self.edge_data = defaultdict(dict)
    
    self.graph_data = defaultdict(dict)
    self.node = content['nodes']                                  
    self.edge = content['edges']
    self.node_data.update(content['node_data'])
    self.edge_data.update(content['edge_data'])
    self.graph_data.update(content['graph_data'])
    
    self.fill_node_edge_dd()
    self.model_versions_dd.selected_value = self.model_id

    self.redraw_graph()
#   def load_click(self, **event_args):
#     """This method is called when the button is clicked"""
#     user = anvil.users.get_user()
#     if not user:
#       c = confirm("In order to load a model, you need to sign in. Do you wish to sign in now?")
#       if c:
#         anvil.users.login_with_form()
#     user = anvil.users.get_user()
    
#     if user:
#       models = anvil.server.call('get_models', user=user)
#       t = DropDown(items=models)
#       c = confirm("Select model to be loaded", content=t, buttons=[('OK', 'ok'), ('Cancel', 'cancel')])
#       name=t.selected_value
#       content=anvil.server.call('load_model', user=user, name=name)
#       #self.node = defaultdict(dict).update(content['nodes'])                                  
#       #self.edge = defaultdict(dict).update(content['edges'])
#       self.node_data = defaultdict(dict)
#       self.edge_data = defaultdict(dict)
      
#       self.graph_data = defaultdict(dict)
#       self.node = content['nodes']                                  
#       self.edge = content['edges']
#       self.node_data.update(content['node_data'])
#       self.edge_data.update(content['edge_data'])
#       self.graph_data.update(content['graph_data'])
      
#       self.node_dropdown.items = [(self.node[node_id]['name'], node_id) for node_id, content in self.node.items()]
#       self.edge_dropdown.items = [(self.edge[edge_id]['name'], edge_id) for edge_id, content in self.edge.items()]
#       self.redraw_graph()
      
  def front_page_click(self, **event_args):
    """This method is called when the link is clicked"""
    open_form('front')

  def distribution_drop_down_change(self, **event_args):
    self.parameter2.visible=False
    self.parameter3.visible=False
    
    parameters = self.distribution_drop_down.selected_value.split('(')[1].strip(')')
    parameters=parameters.split(',')
    self.parameter1.placeholder = parameters[0]
    self.parameter1.visible=True

    if len(parameters)>1:
      self.parameter2.placeholder = parameters[1]
      self.parameter2.visible=True
    if len(parameters)>2:
      self.parameter3.placeholder = parameters[2]
      self.parameter3.visible=True

    
    #self.distribution_drop_down.selected_value.split('(')[1].strip(')')
    #self.parameters.visible=True
    #self.distribution_doc.text=distribution[self.distribution_drop_down.selected_value]['doc']
    pass

  def parameter1_pressed_enter(self, **event_args):
    """This method is called when the user presses Enter in this text box"""
    if (self.parameter2.visible == True) and (self.parameter2.text==""):
      self.parameter2.focus
    else:
      self.create_attribute()
      
  def parameter2_pressed_enter(self, **event_args):
    """This method is called when the user presses Enter in this text box"""
    if (self.parameter3.visible == True) and (self.parameter3.text==""):
      self.parameter3.focus
    else:
      self.create_attribute()
      
  def parameter3_pressed_enter(self, **event_args):
    """This method is called when the user presses Enter in this text box"""
    self.create_attribute()
      
  def create_attribute(self):
    distribution_text = self.distribution_drop_down.selected_value.split('(')[0].strip(')')
    parameters_text = self.parameter1.text
    self.parameter1.visible=False
    self.parameter1.text=""
     
    if self.parameter2.visible == True:
      parameters_text = parameters_text + ',' + self.parameter2.text
      self.parameter2.visible=False
      self.parameter2.text=""

    if self.parameter3.visible == True:
      parameters_text = parameters_text + ',' + self.parameter3.text
      self.parameter3.visible=False
      self.parameter3.text=""

    full_text=distribution_text + '(' + parameters_text + ')'
    #print(full_text)
    self.distribution_drop_down.selected_value = "Parameters()"
    
    
    if self.down_object=='node':
      self.node_data[self.down_node][self.node_attribute_name.text]= full_text
    elif self.down_object=='edge':
      self.edge_data[self.down_edge][self.node_attribute_name.text]= full_text
    elif self.down_object=='model':
      self.graph_data['model_attrs'][self.node_attribute_name.text]= full_text
    elif self.down_object=='version':
      self.graph_data['version_attrs'][self.node_attribute_name.text]= full_text
  
    self.make_attrs_gui()
  
  def node_positions(self):
    parent=defaultdict()
    children=defaultdict()
    
    for node in self.edge.keys():
      start_node, end_node = node.split(',')
      if start_node in children:
        children[start_node].append(end_node) # better to make it a set?
      else:
        children[start_node]=[end_node]
      if start_node!=end_node:
        parent[end_node]= start_node
    #print('children', children)
    #print('parents', parent)

        
    #end_nodes = [node for node in self.nodes if node not in parent.values()]
    end_nodes = [node for node in self.nodes if node not in children]
    level = [self.node[node]['level'] for node in end_nodes]
    zipped = zip(level, end_nodes)
    zipped.sort()
    sorted_end_nodes = [element[1] for element in zipped] 
    #print('sorted_end_notes', sorted_end_nodes)
    
    # defaults 
    # needed for  ys = [self.node[child]['y'] for child in children[node]] to work
    for node in self.nodes:
      self.node[node]['x']=40
      self.node[node]['y']=40
    
    y=40
    dy=0
    # not work well, depends on end notes being sorted in right order, better uselevel info
    for node in sorted_end_nodes:
      self.node[node]['y']=40+dy
      dy=dy+80
      indent=node.count('_')
      self.node[node]['x']=40+indent*80
      #self.node[node]['path']=node
    children_nodes = end_nodes
    #print('cnodes',children_nodes)
    
    while True:
      parents=['_'.join(node.split('_')[:-1]) for node in children_nodes]
      #print('parents', parents)
      for node in set(parents):
        #print('now node', node)
        ys = [self.node[child]['y'] for child in children[node]]
        maxy = max(ys)
        miny = min(ys)
        if len(ys)==1:
          parent_y = ys[0]
        else:
          parent_y = int((miny+maxy)/2)
         
        self.node[node]['y']=parent_y
        self.node[node]['x']=40+node.count('_')*80
        #self.node[node]['path']=node
      # throw out if you have reached root
      children_nodes=[node for node in parents if '_' in node]
      #print(children_nodes)
      if len(children_nodes)==0:
        break
    #print('after pos',self.node)
    #print('after pos',self.edge)
    
    
  def node_position_from_level(self):
    parent=defaultdict()
    children=defaultdict()
    
    for node in self.edge.keys():
      start_node, end_node = node.split(',')
      if start_node in children:
        children[start_node].append(end_node) # better to make it a set?
      else:
        children[start_node]=[end_node]
      if start_node!=end_node:
        parent[end_node]= start_node
        
    #end_nodes = [node for node in self.nodes if node not in parent.values()]
    end_nodes = [node for node in self.nodes if node not in children]

    y=40
    dy=0
    
    # not work well, depends on end notes being sortedin right order, better uselevel info
    for node in end_nodes:
      self.node[node]['y']=40+dy
      dy=dy+80
      indent=node.count('_')
      self.node[node]['x']=40+indent*80
      #self.node[node]['path']=node
    children_nodes = end_nodes
    #print('cnodes',children_nodes)
    
    while True:
      parents=['_'.join(node.split('_')[:-1]) for node in children_nodes]
      #print('parents', parents)
      for node in set(parents):
        #print('now node', node)
        ys = [self.node[child]['y'] for child in children[node]]
        maxy = max(ys)
        miny = min(ys)
        if len(ys)==1:
          parent_y = ys[0]
        else:
          parent_y = int((miny+maxy)/2)
         
        self.node[node]['y']=parent_y
        self.node[node]['x']=40+node.count('_')*80
        #self.node[node]['path']=node
      # throw out if you have reached root
      children_nodes=[node for node in parents if '_' in node]
      #print(children_nodes)
      if len(children_nodes)==0:
        break
  
  
      
          
          

  def model_name_dd_change(self, **event_args):
    user_name = self.user_name
    model_name=self.model_name_dd.selected_value
        
    row_content= anvil.server.call('load_latest_row_by_name', 
                              user=user_name, 
                              name=model_name,
                              category='tree')
    
    
    self.model_name = model_name
    self.model_version = row_content['version']
    self.model_id = row_content.get_id()
    
    versions = anvil.server.call('get_version2id_list', 
                                 user=user_name,
                                 model_name=model_name,
                                 category='tree')
    
    self.model_versions_dd.items = versions
    
    #self.model_versions_dd.selected_value = row_content['version']
   
    content= row_content['content_dict']
   
    self.node_data = defaultdict(dict)
    self.edge_data = defaultdict(dict)
    
    self.graph_data = defaultdict(dict)
    self.node = content['nodes']                                  
    self.edge = content['edges']
    self.node_data.update(content['node_data'])
    self.edge_data.update(content['edge_data'])
    self.graph_data.update(content['graph_data'])
    
    self.fill_node_edge_dd()
    
    #self.node_dropdown.items = [(self.node[node_id]['name'], node_id) for node_id, content in self.node.items()]
    #self.edge_dropdown.items = [(self.edge[edge_id]['name'], edge_id) for edge_id, content in self.edge.items()]
    
    self.redraw_graph()

  def fill_node_dd(self):
    self.node_dropdown.items =[(content['name'], node) for node, content in self.node.items()]
       
  def fill_edge_dd(self):
    self.edge_dropdown.items =[(content['name'], edge) for edge, content in self.edge.items()]
  
  def fill_node_edge_dd(self):
    self.node_dropdown.items =[(content['name'], node) for node, content in self.node.items()]
    self.edge_dropdown.items =[(content['name'], edge) for edge, content in self.edge.items()]
  
    
    
  def model_versions_dd_change(self, **event_args):
    """This method is called when an item is selected"""
    #open_form('MarkovGui', model_id=self.model_versions_dd.selected_value)
    self.load_click(model_id = self.model_versions_dd.selected_value, category='tree')

#   def save_as_click(self, **event_args):
#     t = TextBox(placeholder="Name of model")
#     alert(content=t, title="Enter the name of the model")
#     model=self.pack_model()
#     self.model_name=t.text    
#     anvil.server.call("save_new_model",
#                       model=model,
#                       name=t.text, 
#                       user=self.user_name,
#                       version = self.model_version)


  
  def save_as_click(self, **event_args):
        
    both = FlowPanel()

    t = TextBox(placeholder="Name of model")
    v = TextBox(placeholder="Version description")
  
    both.add_component(t)
    both.add_component(v)
     
#     t.set_event_handler("pressed_enter", enter_pressed)
#     v.set_event_handler("pressed_enter", enter_pressed)
     
    
    c= confirm(content=both, 
               title="Enter the file information",
               buttons=[('OK', 'OK'), ('Cancel','Cancel')])
    
    if c=='OK':

      model=self.pack_model()
      self.model_name=t.text    
      self.model_version=v.text
   
      anvil.server.call("save_new_model",
                      model=model,
                      name=self.model_name, 
                      user=self.user_name,
                      version = self.model_version,
                      category='tree')
      
      self.model_name_dd.items = anvil.server.call('get_models', 
                                                 user=self.user_name,
                                                 category='tree')
      
      self.model_name_dd.selected_value = self.model_name
      
      self.model_id = anvil.server.call('get_row_id', 
                                         user=self.user_name, 
                                         model_name=self.model_name,
                                         version = self.model_version,
                                         category='tree')
      
      versions = self.model_versions_dd.items
      versions.append((self.model_version, self.model_id))
      
      self.model_versions_dd.items = versions
  
      self.model_versions_dd.selected_value = self.model_id

  def layout_click(self, **event_args):
    pos = anvil.server.call('get_pos', 
                                nodes=self.node, 
                                edges=self.edge, 
                                edge_data=self.edge_data, 
                                node_data=self.node_data, 
                                orientation='horizontal')
    for node, xy in pos.items():
        self.node[node]['x'] = xy[0]
        self.node[node]['y'] = 400-xy[1]
    self.redraw_graph()

  def model_name_btn_click(self, **event_args):
    """This method is called when the button is clicked"""
    self.down_object = 'model'
    self.make_attrs_gui()

  def model_version_btn_click(self, **event_args):
    """This method is called when the button is clicked"""
    self.down_object = 'version'
    self.make_attrs_gui()

  def plotly_plot_double_click(self, points, **event_args): 
    self.plotly_plot.data = [
      go.Scatter(
        x = [1, 2, 3],
        y = [3, 1, 6],
        marker = go.Marker(
          color= 'rgb(16, 32, 77)'
        )
      ),
      go.Bar(
        x = [1, 2, 3],
        y = [3, 1, 6],
        name = 'Bar Chart Example'
      )
    ]

  def plotly_plot_show(self, **event_args):
    self.plotly_plot.data = [
      go.Scatter(
        x = [1, 2, 3],
        y = [3, 1, 6],
        marker = go.Marker(
          color= 'rgb(16, 32, 77)'
        )
      ),
      go.Bar(
        x = [1, 2, 3],
        y = [3, 1, 6],
        name = 'Bar Chart Example'
      )
    ]

  def simulate_btn_click(self, **event_args):
    """This method is called when the button is clicked"""
    
    paths = get_all_leaf_paths(edges=self.edge, root=self.down_node)
    
    self.assign_relations()
    
    # if click on end node, compute costs and benefits for that path only
    if self.down_node in self.end_nodes:
      paths = [path for path in paths if path[-1]==self.down_node]
    
    costs=[]
    benefits=[]
    self.node_data_num = fix_missing(paths, self.node_data_num)
    
    for n in range(300):     
      defaults={}        
      
      for name, expr in self.graph_data['model_attrs'].items():
        num = text2num(expr)
        self.graph_data_num['model_attrs'][name] = num
        defaults[name] = num
      
      for node, attrs in self.node_data.items():
        for name, expr in attrs.items():
          self.node_data_num[node][name] = text2num(expr, defaults=defaults)
      
      cost = calc_cost(paths=paths, 
                       node_data_num=self.node_data_num)
      costs.append(cost)
      
      benefit=calc_benefit(paths=paths,
                           node_data_num=self.node_data_num)
      benefits.append(benefit)
      #print(n, cost, benefit)
      
    trace1 = go.Scatter(x = costs,
                       y = benefits,
                       mode = 'markers',
                       opacity=0.5)
    
    trace2 = go.Scatter(x = [sum(costs)/len(costs)],
                       y = [sum(benefits)/len(benefits)],
                       mode = 'markers',
                       marker = dict(
                        size = 20,
                        color = 'rgba(255, 182, 193, .9)'))
    
    self.plotly_plot.data = [trace1, trace2]
    return costs, benefits
  
  def assign_relations(self):
    parent={}
    children={}
    
    for edge in self.edge.keys():
      start_node, end_node = edge.split(',')
      if start_node in children:
        children[start_node].append(end_node)
      else:
        children[start_node]=[end_node]
      if start_node!=end_node:
        parent[end_node]= start_node
    
    nodes = self.nodes
    
    end_nodes = [node for node in nodes if node not in parent.values()]
    root_node = list(set(children.keys()) - set(parent.keys()))[0]

    self.parent_node=parent
    self.children_nodes=children
    self.root_node=root_node
    self.end_nodes=end_nodes
    
    
  def save_new_version_click(self, **event_args):
    """This method is called when the button is clicked"""
    v = TextBox(placeholder="Version description")
    
    c= confirm(content= v, 
               title="Enter the file information",
               buttons=[('OK', 'OK'), ('Cancel','Cancel')])
    if c=='OK':
      model=self.pack_model()  
      self.model_version=v.text
      
      anvil.server.call("save_new_model",
                      model=model,
                      name=self.model_name, 
                      user=self.user_name,
                      version = self.model_version,
                      category='tree')
      
      self.model_id = anvil.server.call('get_row_id', 
                                         user=self.user_name, 
                                         model_name=self.model_name,
                                         version = self.model_version,
                                         category='tree')
      
      versions = self.model_versions_dd.items
      versions.append((self.model_version, self.model_id))
      
      self.model_versions_dd.items = versions

      self.model_versions_dd.selected_value = self.model_id


  def icer_btn_click(self, **event_args):
    """This method is called when the button is clicked"""
    self.assign_relations()
    items=self.node_dropdown.items
    self.icer_model1.items=items
    self.icer_model2.items=items
    children_of_root = self.children_nodes[self.root_node]
    self.icer_model1.selected_value = children_of_root[0]
    self.icer_model2.selected_value = children_of_root[1]
    self.icer_model1.visible = True
    self.icer_model2.visible = True
    

  def run_icer_btn_click(self, **event_args):
    """This method is called when the button is clicked"""
    self.down_node=self.icer_model1.selected_value
    cost1, benefit1 = self.simulate_btn_click()
    self.down_node=self.icer_model2.selected_value
    cost2, benefit2 = self.simulate_btn_click()
    dc = [c[0]-c[1] for c in zip(cost1, cost2)]
    db = [b[0]-b[1] for b in zip(benefit1, benefit2)]
    trace1 = go.Scatter(x = dc,
                       y = db,
                       mode = 'markers',
                       opacity=0.5)
    
    trace2 = go.Scatter(x = [sum(dc)/len(dc)],
                       y = [sum(db)/len(db)],
                       mode = 'markers',
                       marker = dict(
                        size = 20,
                        color = 'rgba(255, 182, 193, .9)'))
    
    self.plotly_plot.data = [trace1, trace2]
    return dc, db
  

    

  def acceptability_curve_btn_click(self, **event_args):
    dc, db = self.run_icer_btn_click()
    ratios = [c/b for c, b in zip(dc, db)]
    n=len(ratios)
    belows=[]
    
    x = range(0, 1000000, 10000)
    for threshold in x:
      below = [ratio<threshold for ratio in ratios]
      pct = sum(below)/n
      belows.append(pct)
      
    trace1 = go.Scatter(x = x,
                       y = belows,
                       mode = 'lines',
                       opacity=0.5)
    self.plotly_plot.data = [trace1]
      

  def get_last_model_btn_click(self, **event_args):
    user = anvil.users.get_user()
    last_model_id = user['last_model_id']
    self.load_click(model_id=last_model_id)

  def new_model_btn_click(self, **event_args):
    """This method is called when the button is clicked"""
    open_form('TreeGui')

  def evsi_btn_click(self, **event_args):
    """This method is called when the button is clicked"""
    pass

  def delete_btn_click(self, **event_args):
    """Delete object clicked"""
    if self.down_object=='node':
      self.delete_node_click()
    elif self.down_object=='edge':
      self.delete_edge_click()
    elif self.down_object=='attribute':
      self.delete_attribute_click()
    elif self.down_object=='version':
      self.delete_version_click()
    elif self.down_object=='model':
      self.delete_model_click()
    

  def rename_btn_click(self, **event_args):
    """This method is called when the button is clicked"""
    self.object_name.visible=True
    self.object_name.focus()



































  
# Based on https://maprantala.com/2010/05/16/measuring-distance-from-a-point-to-a-line-segment/
def lineMagnitude (x1, y1, x2, y2):
    lineMagnitude = math.sqrt(math.pow((x2 - x1), 2)+ math.pow((y2 - y1), 2))
    return lineMagnitude

#Calc minimum distance from a point and a line segment (i.e. consecutive vertices in a polyline).
def DistancePointLine (px, py, x1, y1, x2, y2):
    #http://local.wasp.uwa.edu.au/~pbourke/geometry/pointline/source.vba
    LineMag = lineMagnitude(x1, y1, x2, y2)

    if LineMag < 0.00000001:
        DistancePointLine = 9999
        return DistancePointLine

    u1 = (((px - x1) * (x2 - x1)) + ((py - y1) * (y2 - y1)))
    u = u1 / (LineMag * LineMag)

    if (u < 0.00001) or (u > 1):
        #// closest point does not fall within the line segment,
        # take the shorter distance
        #// to an endpoint
        ix = lineMagnitude(px, py, x1, y1)
        iy = lineMagnitude(px, py, x2, y2)
        if ix > iy:
            DistancePointLine = iy
        else:
            DistancePointLine = ix
    else:
        # Intersecting point is on the line, use the formula
        ix = x1 + u * (x2 - x1)
        iy = y1 + u * (y2 - y1)
        DistancePointLine = lineMagnitude(px, py, ix, iy)

    return DistancePointLine

  
  

def __str2model(model, tabs=None):
    
    rows = model.splitlines()
    
    # substitute tab with space    
    if tabs:
        indent=[4*(len(row) - len(row.lstrip(' '))) for row in rows]
    else: 
        indent=[len(row) - len(row.lstrip(' ')) for row in rows]
         
    #delete comment rows and split rows with semicolon
    newrows=[]
    for row in rows:
        if row.startswith('#'):
            row=''
        if ';' in row:
            indent=len(row)-len(row.lstrip())
            lines = row.split(';')

            for line in lines:
                newrow=' '*indent + line.strip()
                newrows.append(newrow)
        else:
            newrows.append(row)
    rows=newrows
    
    # remove empty lines
    rows = [row for row in rows if row.strip()!='']
    
    previous_indent=0
    all_nodes=[]
    all_data={}
    
    for row in rows:
        indent=len(row)-len(row.lstrip())
        row=row.strip()
        
        #subtree
        if (row.startswith('subtree')) and (indent>0):
            subtree = [node for node in all_nodes if node.startswith(row)]
            renamed = [node.replace('subtree', path) for node in subtree]
            all_nodes.extend(renamed)
            #print('hei')
            previous_indent=indent
        else:
            if indent==0:
                path=row
            elif indent > previous_indent:
                path=path+'.'+row
            elif indent < previous_indent:
                
                go_back=int((previous_indent - indent)/4)
                #print(go_back, previous_indent,  indent)
                #splitted = path.split('.')
                #path = '.'.join(splitted[0:max-go_back]) + '.' +  row
                path=path.rsplit('.',go_back+1)[0] + '.' +  row
            elif indent == previous_indent:
                path=path.rsplit('.',1)[0] + '.' + row
            previous_indent=indent
            #print(path)
            all_nodes.append(path)
            path = path.split('=')[0]
    # umbrella.sun.p=0.9
    structural_nodes=[]
    for node in all_nodes:
        if '=' in node:
            structure, data = node.split('=')
            structure=structure.strip()
            data=data.strip()
            node_id, attr = structure.rsplit('.',1)
            if node_id in all_data:
                all_data[node_id].update({attr:data})
            else:
                all_data[node_id]={}
                all_data[node_id].update({attr:data})
                
        else:
            structural_nodes.append(node)
            
    return structural_nodes, all_data

    
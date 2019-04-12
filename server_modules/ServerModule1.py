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

# -*- coding: utf-8 -*-
"""
Created on Sun Sep 10 00:34:08 2017

@author: hmelberg_adm
"""
#%%

import pandas as pd
import numpy as np
from asteval import Interpreter

#import toytree
#import toyplot

import re
from collections import defaultdict
from collections import Counter
import functools
import operator

# from ete3 import Tree
# from types import SimpleNamespace
# from treelib import Tree, Node
# from operator import itemgetter
# from decimal import *


#%%   
class DecisionModel():
    def __init__(self, nodes=None, data=None):
        if nodes:
            self.nodes=nodes
        else:
            self.nodes=[]
        self.data=defaultdict(dict)
        if data:
            self.data.update(data)
        self.num=defaultdict(dict)
        
                  
    def add(self, parent, child=None, **data):
        """
        Inserts a child node under a parent node (with optional data)
        
        Can also insert 
            - multiple children (list of children)
            - a subtree (refer to other trees using NAME.SUBTREE)
            - data that belongs to the node (probability, utility, cost, benefits)
            
        Examples
            dt.insert('umbrella', 'rain', p=0.1)
            dt.insert('umbrella', 'rain, sun')
            dt.insert('umbrella --> rain (p=0.1), sun(p=0.9)') #todo
            dt.insert('umbrella --> subtree.weather') ##todo
        """
        
        # shortcut
        if '-->' in parent:
            parent, child = parent.split('-->') #need to strip also?
            parent=parent.strip()
            child=child.strip()
        # if parent does not exist
        if parent not in self.nodes:
            # search for parent and autoadd if not found and autocreate is true
            self.nodes.append(parent)
            
        node=parent + '.' + child
        self.nodes.append(node)
        if data:
            self.data[node]=data
        
    def add_from_string(self, model):
        nodes, data = _str2model(model)
        self.nodes.extend(nodes)
        self.data.update(data)

    def remove(self, node):
        self.nodes.remove(node)
        self.data.remove(node)
        #self._children.remove(node_id)
            
    def root(self, node=None, short=False):
        if node:
            root = _first_name(node)
        else:
            nodes=self.nodes
            root = {_first_name(node) for node in nodes}
            #slower, but more readable than 
            #{node.split('.',1)[0] for node in nodes}
            if len(root)==1:
                root=list(root)[0]
            else:
                root=list(root)
        return root
    
    def children(self, node, short=False):
        decendants= [node_id for node_id in self.nodes if node_id.startswith(node)]
        print(node)
        decendants.remove(node)
        if len(decendants)>0:
            count = node.count('.')+2
            children = {'.'.join(node.split('.')[0:count]) for node in decendants}
            if short:
                children = {node.rsplit('.',1)[1] for node in children}
            children=list(children)
        else:
            children=list()
        return children
    
    def siblings(self, node):
        decendants=self.decendants(node)
        ziblings = [node.split('.',1)[0] for node in decendants]
        return ziblings
    
    def decendants(self, node):
        decendants = [node_id for node_id in self.nodes 
                      if node_id.startswith(node)]
        
        # not a decendant of yourself
        decendants.remove(node)
        
        return decendants
    
    def ancestors(self, node, short=False):
        if short:
            ancestors=node.split('.')
        else:
            ancestors=self.path(node)
        return ancestors
    
    def parent(self, node, short=False, level=None):
        if level>0:
            parent=self.grandparent(node, greatness=level-1)
        elif '.' not in node:
            parent=None
        elif short:
            parent=node.split('.')[-2]
        else:
            parent=node.rsplit('.',1)[0]
        return parent
    
    def grandparent(self, node, short=False, greatness=0):
        if node.count('.')<greatness+2:
            grandparent=None
        else:
            grandparent=node.split('.')[:-(greatness+3)]
            grandparent=".".join(grandparent)
            if short:
                grandparent=_short(grandparent)
        return grandparent 
    
    def leaves(self, node=None, short=False):        
        if node:
            decendants=self.decendants(node)
        else:
            decendants=self.nodes
            
        leaves=[node for node in decendants if self.is_leaf(node)]
        
        if short:
            leaves=[node.rsplit('.',1)[1] for node in decendants if leaves]
        return leaves
    
    def depth(self, node=None):
        leaves=self.leaves(node=node)
        leaf_depths = [node.count('.') for node in leaves]
        depth=max(leaf_depths)+1
        return depth
        
            
    def is_leaf(self, node):
        if self.children(node):
            return False
        else:
            return True
        
    def node_data(self, node, attr=None):
        if attr:
            return self.data[node][attr]
        else:
            return self.data[node]

    def path_data(self, node, attr, default=0, dropna=False):
        data = [self.data[node].get(attr, default) for node in self.path(node)]
        return data
    
    def path_evaluated(self, node, attr, default=0):
        if self.num:
            data = [self.num[node].get(attr, default) for node in self.path(node)]
        else:
            data=[]
            print("""Warning: Empty list. The path has not been evaluated. 
                  Use evaluate_data to evaluate the data in the model""")
        return data
            
    def set_data(self, node, **data):
        self.data[node]=data
        
    def evaluate_data(self, node=None, attr='p'):
        self.num.update(_evaluate_data(self.data))
    
    def path(self, node):
        node_ids =[node.rsplit('.',n)[0] for n in range(node.count('.')+1)]
        node_ids.reverse()
        return node_ids

    def path_ev(self, node, p='p', attr='u'):
        #nodes = self.path(node)
        p = self.path_evaluated(node, p, default=1)
        v = self.path_evaluated(node, attr)
        
        leaf_p = functools.reduce(operator.mul, p, 1)
        leaf_v = sum(v) #reduce(operator.sum, valuelist, 1)
        print(node, p,v,leaf_p, leaf_v)
        return leaf_p * leaf_v
    
    def expected_value(self, node, attr='u', p='p'):
        relevant_leaves = self.leaves(node=node)
        ev_list= [self.path_ev(leaf) for leaf in relevant_leaves]
        print(ev_list)
        ev_sum = sum(ev_list)
        return ev_sum
    
    def to_string(self, indent=4):
        rows=[]
        space=' '
        
        if 'default' in self.data:
            rows.append('default')
            for attr, data in self.data.default.items():
                if attr:
                    text = indent*level*space+attr+ '=' + str(data)
                    rows.append(text)
            
        for node in self.nodes:
            level=node.count('.')
            if '.' in node:
                last_name = node.rsplit('.',1)[1]
            else:
                last_name=node
                
            rows.append(indent*level*space+last_name)
            
            if self.data[node]:
                for attr, data in self.data[node].items():
                    if attr:
                        text=indent*(node.count('.')+1)*space+attr+'='+data
                        rows.append(text)
        model = "\n".join(rows)
        return model
    
    def to_dot(self, node=None):
        dot=[]
        nodes=self.nodes
        data=self.data
        leaves=self.leaves(node=node)
        
        rows = [f"{node.replace('.','___')} [label={_last_name(node)}]" for node in nodes]
        
        dot = ';\n'.join(rows)
        
        edges=set()
        
        for node in nodes:
            children=self.children(node)
            edges.update({f'{node} -> {child}' for child in children})
        edges = ";\n".join(list(edges))
        edges=edges.replace('.','___')
        dot=dot+edges+';'
        return dot
        
#        graph graphname {
#     // This attribute applies to the graph itself
#     size="1,1";
#     // The label attribute can be used to change the label of a node
#     a [label="Foo"];
#     // Here, the node shape is changed.
#     b [shape=box];
#     // These edges both have different line properties
#     a -- b -- c [color=blue];
#     b -- d [style=dotted];
#     // [style=invis] hides a node.
#   }
    def to_newick(self, node=None, include_data=True, attr=None):
        root = self.root(node=node)
        
        if isinstance(root, str):
            newick = f'&{root}&'
        else:
            root = ['&'+root+'&' for root in root]
            newick='('+",".join(root)+')Root'
       
        def insert_children(node):
            children=self.children(node)
            if children:
                children = ['&'+child+'&' for child in children]
                children_str=','.join(children)
                text=f'({children_str})&{node}&'
            else:
                text=f'&{node}&'
            return text
              
        previous_children=[root]
        
        insert=True
        
        while insert:
            new_children=[]
            
            for node in previous_children:
                if not self.is_leaf(node):
                    newick=newick.replace(f'&{node}&', insert_children(node))
                    new_children.extend(self.children(node))
            if not new_children:
                insert=False
                
            previous_children=new_children
            
        if attr:
            
            for node, attrs in self.data.items():
                data=[f'{attr}={value}' for attr,value in attrs.items()]
                data=':'.join(data)
                #newick=newick.replace(f'&{node}&', f'&{node}&[&&NHX:{data}]')
                newick=newick.replace(f'&{node}&', f'[&&NHX:{data}&{node}&')

                #[&&NHX:TagID1=value1:TagID2=value2]
            
        
        for node in self.nodes:
            newick=newick.replace(f'&{node}&',_last_name(node))
        
        return newick
    
    def psa(self, node=None, n=1000, probability='p', benefit='b', cost='c'):
        cost={}
        benefit={}
        
        if not node:
            node=self.root()
        
        for n in range(n):
            self.evaluate_data(node) # attr too?
            cost[n]=self.expected_value(node, attr='c')
            benefit[n]=self.expected_value(node, attr='b')
            
        return cost, benefit
    
    def evpi_individual(self, node=None, alternative=None, n=1000, probability='p', benefit='b', cost='c'):
        self.psa(node=node, n=n, probability=probability, benefit=benefit, cost=cost)
        net_benefit = benefit - cost
        if alternative:
            self.psa(node=alternative, n=n, probability=probability, benefit=benefit, cost=cost)
            alternative_net_benefit = benefit - cost
        else:
            alternative=0
            
        yes = (net_benefit>0)    
        n_yes = sum(yes)
        
        ev_yes = net_benefit/n
        ev_no = alternative_net_benefit/n
        difference = yes_net_benefit - alternative_net_benefit
        max_possible = [max(x) for x in zip(yes_benefit,no_benefit)]
        
        if ev_yes> ev_no:
            actual_benefit=ev_yes
        else:
            actual_benefit=en_no
        
        benefit_perfect_info = (max_possibe/n)- actual_benefit
        
        return benefit_perfect_info
    
    def evpi_population(self, node=None, alternative=None, discount=0.04, pop_size=1000, years=10, n=1000, probability='p', benefit='b', cost='c'):
        self.evpi_individual(node=node, n=n, probability=probability, benefit=benefit, cost=cost)
        evpi_population = sum([individual_evpi/(1+discount)**year for year in range(years)])
        return evpi_population

    def plot_psa(self, node=None, n=1000, probability='p', benefit='b', cost='c', threshold=None):
        costs, benefits = psa(self, node=None, n=1000, probability='p', benefit='b', cost='c')
        img=plotly.scatterplot(x=costs, y=benefits)
        # img.line() # threshold line
        return img
    
    def results_plot_psa(self, threshold=None):
        costs, benefits = self.results['psa']
        img=plotly.scatterplot(x=costs, y=benefits)
        # img.line() # threshold line
        return img
    def _calc_results(self, node=None, alternative=None, n=1000, probability='p', benefit='b', cost='c'):
        costs, benefits = self.psa(node=node, n=n, probability=probability, benefit=benefit, cost=cost)
        if alternative:
            alt_cost, alt_benefits = self.psa(node=alternative, n=n, probability=probability, benefit=benefit, cost=cost)
        else:
             alt_cost, alt_benefits =0
        return costs, benefits, alt_costs, alt_benefits
        
    def results_plot_icer(self):
      pass
        
    
    def results_plot_acceptability_curve(self):
        costs, benefits = self.results['psa']
        c_div
        
            
        
        
    def icer():
        pass
        
    def view():
        pass
    
    def show():
        pass
    
    def plot(engine='toytree'):
        
        pass
        
#%%
# helper functions     

def _first_name(node):
    if isinstance(node, str):
        fname= node.split('.',1)[0]
    elif isinstance(node, list):
        fname= [n.split('.',1)[0] for n in node]
    else:
        print("Error. Must be string or list")
        fname=None
    return fname

def _last_name(node):
    if (isinstance(node, str)) and ('.' in node):
        lname= node.rsplit('.',1)[1]
    elif (isinstance(node, str)) and ('.' not in node):
        lname= node
    elif isinstance(node, list):
        lname= [_last_name(n) for n in node]
    else:
        print("Error. Must be string or list")
    return lname  
    
def _short(node):
    short=_last_name(node)
    return short

    
#%% 
to_beta="""def to_beta(mean,sd):
    a=((mean**2 * (1-mean)) / sd**2) - mean
    b= a*((1-mean)/mean)
    return random.beta(a,b)"""

to_gamma="""def to_gamma(mean,sd):
    a=mean**2/sd**2
    b=sd**2/mean
    return random.gamma(a,b)"""
        
def _evaluate_data(data):
    num=defaultdict(dict)    
    aeval=Interpreter()     
    aeval(to_beta)
    aeval(to_gamma)
    #data[taxi][default] = 500
    #data[node][attr] = 500
    num['default']={}
    if 'default' in data:
        for attr, expr in data['default'].items():
            expr=expr.replace("[", "['").replace("]","']")
            aeval(f"{attr}={expr}")
            num['default'][attr]=aeval.symtable[attr]
            # what is a default expr has a positional reference tht has not yet been calculated?
            #del data['default']
    
    for node, attrs in data.items():
        if node != 'default':
            num[node]={}
            attrset=set()
            for attr, expr in attrs.items():
                try:
                    expr=expr.replace("[", "['").replace("]","']")
                    print((f"{attr}['{node}']={expr}"))
                    if attr not in attrset:
                        aeval(f"{attr}=dict()")
                        attrset.add(attr)
                    aeval(f"{attr}['{node}']={expr}")
                    num[node][attr]=aeval.symtable[attr][node]
                except:
                    pass
                    # a text variable that cannot be made numeric
                    # print('error',expr)
    
    # do a second sweep to catch references to nodes not calculated?
    # handle "rest" issues
    # problem with circularity (references to references to references .. may end up never being calculated?)
    # problem with second sweep and keeping old variables (for some) until they are recalculatd, so new is based on old, while new new is draws again, so the relationship is invalidated?
    return num
#%%

#@anvil.server.callable
def _str2model(model, tabs=None):
    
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
            print('hei')
            previous_indent=indent
        else:
            if indent==0:
                path=row
            elif indent > previous_indent:
                path=path+'.'+row
            elif indent < previous_indent:
                
                go_back=int((previous_indent - indent)/4)
                #print(go_back, previous_indent,  indent)
        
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

#%%
    
#(A:0.35,(B:0.72,(D:0.60,G:0.12):0.64[&&NHX:conf=0.01:name=INTERNAL]):0.56);
#
#[&&NHX:TagID1=value1:TagID2=value2]

# check each node and put all children in a list to the left enclosed by parenthesis - recursive
def tree2newick(self, node=None):
    new =[]
    
    if node:
        nodes = self.decendants(node)
    else:
        nodes=self.nodes
        
    root = self.root(nodes)
    
    if isinstance(root, str):
        newick = root
    else:
        newick='('+",".join(root)+')Root'
    
    # wasteful but succinct
    for n in range(self.depth(node=node)):
        nodes = newick.split(',')
        nodes = [node.strip('(').strip(')')]
        for node in nodes:
            children=self.children(node)
            if children:
                children_str=",".join(children)
                newick.replace(node, f"({children_str}){node}")
    return newick

    
    
    
        

def tree2newick(tree):
    """ 
    converts the tree desciptions of the model to a newick string 
    
    newick string format of a tree is useful for visualisations
    since several libraries use this format to draw trees
    """
    
    def expand(tree, node_id):
        children=tree.children(node_id)
        n=[node.identifier for node in children]
        t=[node.tag for node in children]
        s=",".join(n)
        new=f'({s}){node_id}'
        return new
    
    def id2tag(tree):
        uid2tag={}
        for node in tree.all_nodes():
            uid2tag[node.identifier] = node.tag
        return uid2tag

    root=tree.root
    parent_id=[root]
    newick=root
    children_exist=1
    old2new=[]
    new_parents=[]
    
    while children_exist:
        for node in parent_id:
            expanded=expand(tree, node)
            old2new.append({node:expanded})
            node_children = tree.children(node)
            children_id=[node.identifier for node in node_children]
            new_parents.extend(children_id)
        parent_id=new_parents
        if parent_id==[]:
            children_exist=False
        new_parents=[]
    
    newick=root        
    for node in old2new:
        for old, new in node.items():
            if new.startswith('()')==0:
                newick=newick.replace(old, new)
    
    for nid, tag in id2tag(tree).items():
        nid=nid.replace('.', '\.')
        nid=rf"([^.\b])({nid})([^.\b])"
        tag=rf"\g<1>{tag}\g<3>"
        newick=re.sub(nid, tag, newick)
    
    return(newick+';')
 

#%%
def insert_defaults(tree):
    """
    insert default attributes in code for nodes without the attribute 
    """
    rootvar=rootvar2dict(tree)
    root=tree.root
    info = tree.remove_subtree(f'{root}.info')
    
    #insert defaults in code for all nodes without local attr definitions
    for attr in rootvar.keys():
        if 'default' in rootvar[attr].keys():
            for nid, node in tree.nodes.items():
                if attr not in node.data['code'].keys():
                    tree[nid].data['code'][attr] = rootvar[attr]['default']
    
    tree.paste(root, info)
    
    return tree


#%%
def fix_crossref(tree):
    """
    Replace references to other nodes in code attribute with full id address
    
    Note: The format for  cross referene is: attribute[node]
    For instance: 
        p=p[inpatient]    
    referts to the value of "p"  in the node "inpatient"
    
    There may be many nodes labelled "inpatient" with a p attribute, and 
    to select the address of the one to use, the following priority is used: 
    
    1. Root: Attribute defined in root have first priority (if it exist):
        If "inpatient" is found in the root parameters, this value will be used
        
    2. Sibling: If the attribute/node cannot be found in root, search among siblings
        All sibling nodes will be searched and if "inpatient" with an 
        attribute "p" is found, the address of this not will be used.
    
    3. Any (unique) node in the tree
        The whole tree will be searched and if a unique "inpatient" node is founds with an attribute p, this value will be used.
    
    If you want to eliminate the implicit search, you may specify the precise 
    node id you want to refer to:
        p[mxray.no2mxray.hospital]
        
    A node id is the name of all the nodes visited to get to the node
    (including root and the node itself).
    """
    
    rootvars=rootvar2dict(tree)    
    root=tree.root
    
    info = tree.remove_subtree(f'{root}.info')
    
    #all cross references are between [...]
    ref_pattern = re.compile(r"\[(.*?)\]")
    
    #set of all nodetags
    nodes = [node.tag for nid, node in tree.nodes.items()]
    nodepath = {node.tag:nid for nid, node in tree.nodes.items()}
    count_tag = Counter(nodes)
    
    #generate the code expressions to be used to calculate attribute values
    # for all references for all attributes in all nodes
    for nid, node in tree.nodes.items():
        for attr, txt in tree[nid].data['code'].items():
            
            #check if attr has a crossref
            if '[' in txt:
                # there could be many crossrefs in an attribute text
                crossrefs = re.findall(ref_pattern, txt)
                siblings = {nod.tag:nod.identifier for nod in tree.siblings(nid)}
                print(attr, txt)
                new_code=txt
                
                for ref in crossrefs:
                    # is it a reference to a global constant?
                    if (attr in rootvars.keys()) and (ref in rootvars[attr].keys()):
                        code = f"['{ref}']"
                        print('global', attr, ref, code)
                        
                    # is it a full and precise reference?
                    elif '.' in ref:
                        code =  f"['{ref}']"
                        print('full', attr, ref, code)

                        # should check if exist and give error if don't (same for other ifs here)
                    
                    #is it a reference to a neighbour node?
                    elif (ref in siblings.keys()) and (attr in tree[siblings[ref]].data['code'].keys()):
                        # sibling must not only exist, it must also have the attr
                        node_id = siblings[ref]
                        code = f"['{node_id}']"
                        print('sibling', attr, ref, code)
                    
                    #is it a reference to a unique node?
                    elif (ref in nodes) and (count_tag[ref] == 1):
                        node_id = nodepath[ref]
                        code = f"['{node_id}']"
                        print('unique', attr, ref, code)

                    else:
                        print(f"Error: {ref} does not refer to any nodes or global variables")
                        code='error'                        
                    new_code=new_code.replace(f"{attr}[{ref}]",f"{attr}{code}")
                                         
                tree[node.identifier].data['code'][attr] = new_code
    tree.paste(root,info)
    return tree
  
#%%

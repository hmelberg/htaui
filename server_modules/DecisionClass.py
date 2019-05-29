import anvil.facebook.auth
import anvil.google.auth, anvil.google.drive, anvil.google.mail
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.users
import anvil.server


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
from itertools import cycle

import seaborn as sns

@anvil.server.callable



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
        self.code=defaultdict(dict)
        self.result=defaultdict(dict)
        
                  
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
    
    def siblings(self, node, short=False, exclude_self=True):
        decendants=self.decendants(node.rsplit('.',1)[0])
        depth=node.count('.')
        siblings = [node for node in decendants if node.count('.') == depth]
        
        # not your own sibling (or allow it, useful sometimes!)
        if exclude_self:
            siblings.remove(node)
        if short:
            siblings = [node.split('.',1)[-1] for node in siblings]
        return siblings
    
    def decendants(self, node, short=False):
        decendants = [node_id for node_id in self.nodes 
                      if node_id.startswith(node)]
        # not a decendant of yourself
        decendants.remove(node)
        
        if short:
            decendants = [node.split('.',1)[-1] for node in decendants]        
        return decendants
    
    def ancestors(self, node, short=False):
        if short:
            ancestors=node.split('.')
        else:
            ancestors=self.path(node)
        if short:
            ancestors = [node.split('.',1)[-1] for node in ancestors]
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
            leaves=[node.rsplit('.',1)[1] for node in leaves]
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
    
    def unique_name(self, name):
        mentioned = [node for node in self.nodes if name in node]
        leading_up = [node.split(name)[0] for node in mentioned]
        leading_up = set(leading_up)
        if len(leading_up)>1:
            return False        
        elif len(leading_up) == 1:
            return True
        else:
            print("Error: The specified name is not a node name")
        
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
            #for node in self.path(node):
                #print('node, num', node)
                #print(self.num[node])
            data = [self.num[node].get(attr, default) for node in self.path(node)]
        else:
            data=[]
            print("""Warning: Empty list. The path has not been evaluated. 
                  Use evaluate_data to evaluate the data in the model""")
        return data
            
    def set_data(self, node, **data):
        self.data[node]=data
        
    def evaluate_data(self, node=None, attr=None):
        self.code=self.data            

        self._fix_crossreferences()
        code=self.code
        num=_evaluate_data(code,node=node, attr=attr)
        self.num.update(num)
    
    def _evaluate_code(self, node=None, attr=None):
        """
        faster evaluation that evaluate_data 
        assumes that all expressions and cross-references have been fixed
        why?
        used internally for speedups when we know the code has not been changed
        (eg. in psa when runnning same simulation 1000 times, unnecessary 
        to parse text to code 1000 times too)
        """
        self.num.update(_evaluate_data(self.code, node=node, attr=attr))
        
    def path(self, node):
        node_ids =[node.rsplit('.',n)[0] for n in range(node.count('.')+1)]
        node_ids.reverse()
        return node_ids

    def path_ev(self, node, p='p', attr='u'):
        #nodes = self.path(node)
        p = self.path_evaluated(node, attr=p, default=1)
        v = self.path_evaluated(node, attr=attr, default=0)
        
        leaf_p = functools.reduce(operator.mul, p, 1)
        leaf_v = sum(v) #reduce(operator.sum, valuelist, 1)
        #print(node, p,v,leaf_p, leaf_v)
        return leaf_p * leaf_v
    
    def expected_value(self, node, attr='u', p='p'):
        relevant_leaves = self.leaves(node=node)
        ev_list= [self.path_ev(leaf, attr=attr) for leaf in relevant_leaves]
        #print(ev_list)
        ev_sum = sum(ev_list)
        return ev_sum
    
    def to_string(self, indent=4):
        rows=[]
        space=' '
        
        if 'default' in self.data:
            rows.append('default')
            for attr, data in self.data.default.items():
                if attr:
                    text = indent*space+attr+ '=' + str(data)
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
    
    def icer_psa(self, standard, alternative, n=1000, prob='p', cost='c', 
                     effect='u', plot=False):
        delta_cost={}
        delta_effect={}
        parameters={}
        
        self.evaluate_data()
        for n in range(n):
            self._evaluate_code() 
            dc, de = self.icer(standard=standard, alternative=alternative, prob=prob, cost=cost, effect=effect, separate=True)
            delta_cost[n]=dc
            delta_effect[n]=de
            parameters[n] =  _unpack_dict(self.num)
        self.result['icer']['delta_cost']=list(delta_cost.values())
        self.result['icer']['delta_effect']=list(delta_effect.values())
        #params = pd.DataFrame.from_dict(parameters)
        self.result['psa']['parameters'] = parameters
        
        if plot:
            sns.scatterplot(x=list(delta_cost.values()), y=list(delta_effect.values()))
        return delta_cost, delta_effect
    
    def psa(self, node=None, n=1000, probability='p', benefit='u', cost='c', plot=False):
        cost_result={}
        benefit_result={}
        
        if not node:
            node=self.root()
            
        self.evaluate_data()
        
        for i in range(n):
            self._evaluate_code() # attr too?
            cost_result[i]=self.expected_value(node=node, attr=cost)
            benefit_result[i]=self.expected_value(node=node, attr=benefit)
        if plot:
            sns.scatterplot(x=list(cost_result.values()), y=list(benefit_result.values()))
        self.result['psa'][(node, 'cost')]=list(cost_result.values())
        self.result['psa'][(node, 'benefit')]=list(benefit_result.values())
        #todo: consistency in terms: benefits? effect? utility? value?
        #also: use arrays consistently (of floats) faster, more effcient?
        
        return cost_result, benefit_result
    
    def evpi_individual(self, standard=None, alternative=None, n=1000, 
                        probability='p', benefit='u', cost='c', qaly=500_000, 
                        threshold=None, use_info=False):
        # todo: convert benefit to monetary units: multiply with monetary value of a qaly
        
        # use information from existing simulation (psa) is use_info is True
        if use_info:
            costs = self.result['psa'][(standard, 'cost')]
            benefits = self.result['psa'][(standard, 'benefit')]
            if qaly:
                benefits=[qaly * bene for bene in benefits]
            # may also use numpy here
            standard_net_benefit = [b - c for (b, c) in zip(benefits, costs)]
            if alternative:
                costs = self.result['psa'][(alternative, 'cost')]
                benefits = self.result['psa'][(alternative, 'benefit')]
                if qaly:
                    benefits=[qaly * bene for bene in benefits]
            # may also use numpy here
                alternative_net_benefit = [b - c for (b, c) in zip(benefits, costs)]
            else:
                # may neeed to make it an array
                alternative_net_benefit = 0
        
        # create results based on new simulations (the argument use_info is False)
        else:
            costs, benefits = self.psa(node=standard, n=n, 
                                       probability=probability, 
                                       benefit=benefit, 
                                       cost=cost)
            if qaly:
                    #print(benefits, benefits, threshold)
                    #print(type(benefits), type(threshold))
                    benefits=[(qaly * bene) for bene in benefits]
            standard_net_benefit = [b - c for (b, c) in zip(benefits, costs)]
        
            if alternative:
                costs, benefits = self.psa(node=alternative, n=n, probability=probability, 
                                           benefit=benefit, cost=cost)
                if qaly:
                    benefits=[qaly * bene for bene in benefits]
                alternative_net_benefit = [b - c for (b, c) in zip(benefits, costs)]

            else:
                alternative_net_benefit=[0]
            
        ev_standard = sum(standard_net_benefit)/n
        ev_alternative = sum(alternative_net_benefit)/n
        #print(standard_net_benefit, alternative_net_benefit, ev_standard, ev_alternative)
        # cycle is needed since alternative may be zero (a scalar of unequal list length to standard_net_benefit)
        # todo: use arrays insteead of lists? save  time and memory!
        max_possible = [max(x) for x in zip(standard_net_benefit, cycle(alternative_net_benefit))]
        
        if ev_standard> ev_alternative:
            actual_benefit=ev_standard
        else:
            actual_benefit=ev_alternative
            
        print(max_possible, n, actual_benefit)
        
        benefit_perfect_info = (sum(max_possible)/n)- actual_benefit
        
        return benefit_perfect_info
    
    def evpi_population(self, standard=None, alternative=None, 
                        discount=0.04, pop_size=1000, years=10, 
                        n=1000, 
                        probability='p', benefit='u', cost='c', 
                        threshold=None, qaly=500_000):
        individual_evpi=self.evpi_individual(standard=standard, alternative=alternative, n=n, probability=probability, benefit=benefit, cost=cost, threshold=threshold, qaly=qaly)
        evpi_population = sum([individual_evpi/(1+discount)**year for year in range(years)])
        return evpi_population

    def plot_psa(self, node=None, n=1000, probability='p', benefit='b', cost='c', threshold=None):
        costs, benefits = self.psa(self, node=None, n=1000, probability='p', benefit='b', cost='c')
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
                
        
    def icer(self, standard=None, alternative=None, prob='p', cost='c', effect='u', separate=False):
        standard_cost = self.expected_value(node=standard, p=prob, attr=cost)
        standard_effect = self.expected_value(node=standard, p=prob, attr=effect)
        alternative_cost = self.expected_value(node=alternative, p=prob, attr=cost)
        alternative_effect = self.expected_value(node=alternative, p=prob, attr=effect)
        delta_cost =  alternative_cost - standard_cost
        delta_effect =  alternative_effect - standard_effect
        if separate:
            return (delta_cost, delta_effect)
        else:
            return delta_cost/delta_effect
    
        
    def view():
        pass
    
    def show():
        pass
    
    def plot_acceptability_curve(self, threshold=500000):
        accept={}
        dc = self.result['icer']['delta_cost']
        de = self.result['icer']['delta_effect']
        dc=np.array(dc)
        de=np.array(de)
        ratio=dc/de
        total=len(ratio)
        x=np.linspace(1, threshold)
        for i, thr in enumerate(x):
            accept[i]=sum(ratio<thr)/total
        sns.lineplot(x=x, y=list(accept.values()))
    
    def plot_evpi(self, standard, alternative=None, threshold_max=1000000, n=1000):
        evpi_results = {}
        thresholds=list(np.linspace(1,threshold_max))
        
        for i, threshold in enumerate(thresholds):
            evpi_results[i]=self.evpi_population(standard, alternative, threshold=threshold, n=n)
        sns.lineplot(x=thresholds, y=list(evpi_results.values()))
        
    def plot(engine='toytree'):
        
        pass
    
    def _fix_crossreferences(self):
        code=defaultdict(dict)
        for node, data in self.code.items():
            for attr, expr in data.items():
                # no dot in refrence implies shortcut reference to neighbour or unique global
                if '[' in expr: 
                    if '.' not in expr:
                        ref=expr.split("[")[1].strip("]")
                        # is it a reference to a sibling?
                        siblings=self.siblings(node)
                        hit = [nod for nod in siblings if ref == nod.split('.')[-1]]
                        #print('sib og hit', siblings, hit, ref)
                        if len(hit)==1:
                            expr=expr.replace(ref, hit[0])
                        else:
                            # is it a reference to a unique node?
                            if self.unique_name(ref):
                                mentions = [node for node in self.nodes if ref in node]
                                path = mentions[0].split(ref)[0]
                                full_path = path+'.'+ref
                                #print('unique', attr, expr, full_path)
                                expr=expr.replace(expr, full_path)
                    expr=expr.replace("[", "['").replace("]","']") 
                code[node][attr]=expr
        self.code=code
        
    def make_probabilistic(self, node=None, attr=None, uncertainty=0.2):
        data_nodes=self.data
        new_data=defaultdict(dict)
        if node:
            data_nodes={nod:data for nod, data in self.data.items() if node in nod}
            
        if attr:
            attrlist=attr
        else:
            attrlist=set()
            for node, data in data_nodes.items():
                for attr, expr in data.items():
                    attrlist.add(attr)
        #print(attrlist)
        
        for node, data in data_nodes.items():
            for attr, expr in data.items():
                if attr in attrlist:
                    #print(attr)
                    try:
                        num=float(expr)
                        se=num*uncertainty
                        #if (attr=='p') or (attr=='u'):
                        #print('exp', expr)
                        if (attr=='p'):
                            # ad hoc solutons to p smaller or larger than 0
                            # to do: more systematic solution? raise xceptions? warnings?
                            if (num+se)>1: se=1-num
                            if (num-se)<0: se=num
                            new_expr = f'to_beta({expr}, {se})'
                        elif attr =='c':
                            if (num-se)<0: se=num
                            new_expr = f'to_gamma({expr}, {se})'
                        else:
                            new_expr=expr
                            
                    except:
                        #print('except', attr, node)
                        new_expr=expr
                
                new_data[node][attr]=new_expr
        return new_data
    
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
        
def _evaluate_data(data, node=None, attr=None):
    """
    Evaluates text expressions and creates numbers when possible
    """
    num=defaultdict(dict)    
    aeval=Interpreter()     
    aeval(to_beta)
    aeval(to_gamma)
    #data[taxi][default] = 500
    #data[node][attr] = 500
    
    num['default']={}
    if ('default' in data) and (not node) and (not attr):
        for attr, expr in data['default'].items():
            #print('default evals', attr, expr)
            aeval(f"{attr}={expr}")
            num['default'][attr]=aeval.symtable[attr]
            # what if a default expr has a reference that has not yet been calculated?

    
    attrset=set()
#better to have a separate function for isolated node or attr updates?
#    if node:
#        data={nod:data for nod, data in data.items() if nod==node}
#    if attr:
#        new_data=defaultdict(dict)
#        for nod, data in data.items():
#            for attr, expr in data.items():
#                if attr in data:
#                    new_data[node][attr]=expr
#        data=new_data
        
                    
    for node, attrs in data.items():
        if node != 'default':
            num[node]={}
            
            for attr, expr in attrs.items():
                try:
                    if expr == '(rest)':
                        pass
                    else:
                        if attr not in attrset:
                            aeval(f"{attr}=dict()")
                            attrset.add(attr)
                        #print('aeval', attr, node, expr)
                        aeval(f"{attr}['{node}']={expr}")
                        num[node][attr]=aeval.symtable[attr][node]
                except:
                    #print('bad exception', node, attr, expr)
                    pass
  
    for node, attrs in data.items():     
        for attr, expr in attrs.items():
            if expr=='(rest)':
                decendants =  [nod for nod in data.keys() if nod.rsplit('.',1)[0] == node.rsplit('.',1)[0]]
                siblings = [nod for nod in decendants if nod.count('.')==node.count('.')]
                siblings.remove(node)
                values = [num[nod][attr] for nod in siblings]
                num[node][attr] = 1-sum(values)
                    

                    # a text variable that cannot be made numeric
                    # print('error',expr)
    
    # do a second sweep to catch references to nodes not calculated?
    # handle "rest" issues
    # problem with circularity (references to references to references .. may end up never being calculated?)
    # problem with second sweep and keeping old variables (for some) until they are recalculatd, so new is based on old, while new new is draws again, so the relationship is invalidated?
    return num
#%%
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
        if row.strip().startswith('#'):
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
            structural =[node for node in renamed if '=' not in node]
            all_nodes.extend(renamed)
            previous_indent=indent
            # a subtree of only one node (that can be followed by other nodes)
            if len(structural)==1:
                path=path+'.'+row.split('.')[1]
                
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
    
    1. Root: Attribute defined in defaults have first priority (if it exist):
        If "inpatient" is found in the root parameters, this value will be used
        
    2. Sibling: If the attribute/node cannot be found in root, search among siblings
        All sibling nodes will be searched and if "inpatient" with an 
        attribute "p" is found, the address of this not will be used.
    
    3. Any (unique) node in the tree
        The whole tree will be searched and if a unique "inpatient" node is founds with an attribute p, this value will be used.
    
    (todo? 4. unique name w/o root name is also ok?)
    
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
                #print(attr, txt)
                new_code=txt
                
                for ref in crossrefs:
                    # is it a reference to a global constant?
                    if (attr in rootvars.keys()) and (ref in rootvars[attr].keys()):
                        code = f"['{ref}']"
                        #print('global', attr, ref, code)
                        
                    # is it a full and precise reference?
                    elif '.' in ref:
                        code =  f"['{ref}']"
                        #print('full', attr, ref, code)

                        # should check if exist and give error if don't (same for other ifs here)
                    
                    #is it a reference to a neighbour node?
                    elif (ref in siblings.keys()) and (attr in tree[siblings[ref]].data['code'].keys()):
                        # sibling must not only exist, it must also have the attr
                        node_id = siblings[ref]
                        code = f"['{node_id}']"
                        #print('sibling', attr, ref, code)
                    
                    #is it a reference to a unique node?
                    elif (ref in nodes) and (count_tag[ref] == 1):
                        node_id = nodepath[ref]
                        code = f"['{node_id}']"
                        #print('unique', attr, ref, code)

                    else:
                        print(f"Error: {ref} does not refer to any nodes or global variables")
                        code='error'                        
                    new_code=new_code.replace(f"{attr}[{ref}]",f"{attr}{code}")
                                         
                tree[node.identifier].data['code'][attr] = new_code
    tree.paste(root,info)
    return tree
  
#%%
def _unpack_dict(data_nodes, attrs=['p','u','c']):
    new_data={}
    for node, data in data_nodes.items():
        for attr, value in data.items():
            if attr in attrs:
                new_data[f"{node}.{attr}"]=value
    return new_data 
